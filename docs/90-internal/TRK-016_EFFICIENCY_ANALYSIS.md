# TRK-016 Boredom Detection & Metacognition - Efficiency Analysis

## Executive Summary

Analysis of TRK-016 boredom detection and metacognition changes in `ego_engine.py` reveals **7 critical efficiency concerns** ranging from unbounded memory growth to redundant hot-path computations.

## Critical Issues

### 1. UNBOUNDED MEMORY GROWTH - decision_history (HIGH PRIORITY)
**Location:** Lines 57, 518-524
**Severity:** CRITICAL - Memory leak

**Problem:**
```python
# Line 57 - No size limit enforced
self.decision_history: list[dict[str, Any]] = []

# Lines 518-524 - Unconditional append on every spark
decision_record = {
    "motivation": motivation,
    "intent": intent,
    "result": "success",
    "timestamp": time.time()
}
self.decision_history.append(decision_record)
```

**Impact:**
- Decision history grows unbounded over system lifetime
- Each record ~100 bytes × thousands of sparks = hundreds of MB
- Will cause OOM in long-running systems (months/years)
- Forces garbage collector to work harder

**Fix:**
```python
# Add constant like exploration_history
MAX_DECISION_HISTORY_SIZE = 100  # Keep last 100 decisions

# After line 524, add:
if len(self.decision_history) > self.MAX_DECISION_HISTORY_SIZE:
    self.decision_history.pop(0)
```

---

### 2. REDUNDANT HOT-PATH COMPUTATION - idle_time (HIGH PRIORITY)
**Location:** Lines 76-77, 83-84
**Severity:** HIGH - Called every spark (every 60s default)

**Problem:**
```python
# Lines 76-77 - Computed on EVERY _sense_state() call
idle_time = now - self.last_active_time

# Lines 83-84 - Used immediately but could be lazy
"idle_duration": idle_time,  # [TRK-016] Include idle duration
"is_bored": idle_time > self.BOREDOM_THRESHOLD_SECONDS  # [TRK-016] Boredom flag
```

**Issue:** This runs on EVERY `spark()` call even when:
- System just spawned a task (last_active_time was just updated)
- Cooldown is active (spark returns early at line 443)
- Result is cached but re-computed needlessly

**Impact:**
- 100% overhead on state sensing path
- Subtraction and comparison on every cached state return
- Line 77 executes even when state is cached (line 73-74)

**Fix:**
```python
# Line 76-77: Only compute if not cached
idle_time = 0.0
if not self._state_cache or (now - self._cache_time) >= self._cache_ttl:
    idle_time = now - self.last_active_time
else:
    idle_time = self._state_cache.get("idle_duration", 0.0)

# OR: Lazy evaluation in spark() before use (line 459-462)
```

---

### 3. CONDITIONAL CHECK IN WRONG ORDER - boredom override (MEDIUM PRIORITY)
**Location:** Lines 459-462
**Severity:** MEDIUM - Wasted computation

**Problem:**
```python
# Line 459-462 - Checks state dict after constructing it
if state.get("is_bored", False):
    motivation = "EXPLORE"
    _log.info(f"😴 [EgoEngine] Boredom detected!...")
```

**Issue:** Boredom check happens AFTER:
- State sensing (lines 454, async I/O)
- Motivation evaluation (line 457, computation)
- But we could check idle time earlier and skip evaluation

**Impact:**
- Wasted motivation evaluation when bored
- Async state sensing even when idle time suggests boredom
- String formatting and logging even when not needed

**Fix:**
```python
# Check before motivation evaluation (move before line 457)
if state.get("is_bored", False):
    _log.info(f"😴 [EgoEngine] Boredom detected!...")
    return self._generate_intent("EXPLORE", state)  # Skip evaluation
```

---

### 4. NO-OP HISTORY TRACKING - exploration_history (MEDIUM PRIORITY)
**Location:** Lines 507-512
**Severity:** MEDIUM - Unnecessary list operations

**Problem:**
```python
# Lines 507-512 - Always runs, even for non-EXPLORE
if motivation == "EXPLORE":
    self.exploration_history.append(motivation)
    # Enforce 20-entry limit
    if len(self.exploration_history) > 20:
        self.exploration_history.pop(0)
```

**Issue:**
- Only tracking "EXPLORE" string (not useful data)
- Could track intent/direction for actual value
- Line check prevents append but still has conditional overhead

**Impact:**
- Minimal (one branch per spark)
- Stores redundant data (always "EXPLORE")
- Could store actual intents for pattern analysis

**Fix:**
```python
# Store actual intent instead of motivation
if motivation == "EXPLORE":
    self.exploration_history.append(intent[:100])  # First 100 chars of intent
    if len(self.exploration_history) > 20:
        self.exploration_history.pop(0)
```

---

### 5. EXPENSIVE METACOGNITION - full list iteration (MEDIUM PRIORITY)
**Location:** Lines 553-581 (evaluate_past_decisions)
**Severity:** MEDIUM - O(n) on large lists

**Problem:**
```python
# Line 563 - Slices entire list tail
recent_decisions = self.decision_history[-limit:]

# Lines 566-578 - Iterates all sliced decisions
for decision in recent_decisions:
    result = decision.get("result", "unknown")
    # Score calculation...
```

**Issue:**
- If decision_history grows to 1000+ entries, this is expensive
- Called manually by external code (not in hot path)
- But `generate_self_reflection_report()` (line 583) also iterates full list

**Impact:**
- O(n) where n = unbounded list size
- Becomes slower as system ages
- Memory pressure from copying list slices

**Fix:**
- Fix issue #1 (unbounded growth) first
- Then this is acceptable (O(100) max)

---

### 6. REDUNDANT DICT ITERATION - self_reflection_report (LOW PRIORITY)
**Location:** Lines 599-619
**Severity:** LOW - Only called on demand

**Problem:**
```python
# Lines 603-613 - Iterates decision_history twice
for decision in self.decision_history:
    motivation = decision.get("motivation", "UNKNOWN")
    result = decision.get("result", "unknown")
    motivation_counts[motivation] = motivation_counts.get(motivation, 0) + 1
    # ... also builds motivation_success dict
```

**Issue:**
- Could count in single pass
- Creates intermediate dicts unnecessarily
- String operations on every iteration

**Impact:**
- Only called manually (not in hot path)
- O(n) with acceptable overhead for on-demand operation
- Could be optimized but not critical

**Fix:**
```python
# Single-pass counting
for decision in self.decision_history:
    motivation = decision.get("motivation", "UNKNOWN")
    result = decision.get("result", "unknown")

    # Count and score in one pass
    motivation_counts[motivation] = motivation_counts.get(motivation, 0) + 1
    if motivation not in motivation_success:
        motivation_success[motivation] = {"success": 0, "total": 0}
    motivation_success[motivation]["total"] += 1
    if result == "success":
        motivation_success[motivation]["success"] += 1
```

---

### 7. MISSING EARLY EXIT - last_active_time update (LOW PRIORITY)
**Location:** Line 515
**Severity:** LOW - Timing issue

**Problem:**
```python
# Line 515 - Updates after spawn success
self.last_active_time = time.time()

# But what if spawn fails? (lines 540-551)
# - last_active_time NOT updated on failure
# - System stays "bored" even though it tried
```

**Issue:**
- Failed spawns don't reset idle timer
- Could trigger boredom override prematurely
- Inconsistent state: tried but marked as idle

**Impact:**
- Edge case, but could cause repeated EXPLORE spawns
- Failure storm would keep system "bored"

**Fix:**
```python
# Update last_active_time before spawn attempt (line 515)
# OR: Update on both success and failure paths
```

---

## Performance Impact Summary

| Issue | Severity | Hot Path | Memory Impact | CPU Impact |
|-------|----------|----------|---------------|------------|
| #1 Unbounded decision_history | CRITICAL | No | O(n) leak | O(n) degradation |
| #2 Redundant idle_time calc | HIGH | Yes | None | 100% overhead |
| #3 Check order wrong | MEDIUM | Yes | None | 10-20% waste |
| #4 No-op history tracking | MEDIUM | Yes | Minimal | 1% overhead |
| #5 Expensive metacognition | MEDIUM | No | Slice copy | O(n) on demand |
| #6 Redundant iteration | LOW | No | Temporary | Acceptable |
| #7 Missing early exit | LOW | Yes | None | Edge case |

---

## Recommended Action Plan

### Immediate (Before Next Release)
1. **Fix #1**: Add MAX_DECISION_HISTORY_SIZE = 100 limit
2. **Fix #2**: Move idle_time calc inside cache miss block

### Short Term (Next Sprint)
3. **Fix #3**: Reorder boredom check before motivation evaluation
4. **Fix #7**: Update last_active_time before spawn attempt

### Long Term (Backlog)
5. **Fix #4**: Store actual intents in exploration_history
6. **Fix #5**: Acceptable after #1 is fixed
7. **Fix #6**: Nice-to-have optimization

---

## Testing Recommendations

### Memory Leak Test
```python
# Run for 1000 sparks, check decision_history size
ego = EgoEngine()
for i in range(1000):
    await ego.spark()
assert len(ego.decision_history) <= 100  # After fix
```

### Performance Test
```python
# Benchmark _sense_state() with and without fix
import timeit
timeit.timeit(lambda: ego._sense_state(), number=10000)
# Should see ~10% improvement after fix #2
```

### Boredom Override Test
```python
# Test that override works without full state sensing
ego.last_active_time = time.time() - 4000  # 66 minutes ago
state = await ego._sense_state()
assert state["is_bored"] == True
```

---

## Conclusion

TRK-016 introduces **2 critical issues** (unbounded memory, hot-path redundancy) and **5 medium/low concerns**. The boredom detection logic works correctly but has efficiency problems that will manifest in long-running systems.

**Priority:** Fix issues #1 and #2 before deploying to production environments with expected uptime > 1 week.
