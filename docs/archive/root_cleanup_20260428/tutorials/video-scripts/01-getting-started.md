# Video Script: Getting Started with SharedBrain B-OS

**Duration:** 10 minutes  
**Level:** Beginner  
**Target Audience:** First-time users

---

## Scene 1: Introduction (0:00 - 0:30)

### Visual
- Title screen: "SharedBrain B-OS - Getting Started"
- System logo and tagline

### Script
"Welcome to SharedBrain B-OS! In the next 10 minutes, you'll learn how to install, configure, and run your first commands on this distributed AI operating system.

By the end of this video, you'll have B-OS running locally and understand its core concepts."

---

## Scene 2: Prerequisites (0:30 - 1:00)

### Visual
- Terminal window showing version checks
- Text overlay listing requirements

### Script
"Before we begin, ensure you have:
- Python 3.13 or higher
- Git installed
- About 2GB of free disk space

Let's verify:"

```bash
# Terminal commands shown
python3 --version  # Should show 3.13+
git --version
```

---

## Scene 3: Installation (1:00 - 3:00)

### Visual
- Terminal with git clone output
- Progress bar animation

### Script
"First, clone the repository from GitHub:"

```bash
git clone https://github.com/starlink-awaken/SharedBrain.git
cd SharedBrain
```

"Now let's set up a virtual environment - this keeps our dependencies isolated:"

```bash
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

"Install the dependencies:"

```bash
pip install -r requirements.txt
```

"This may take a few minutes. [PAUSE for installation]"

---

## Scene 4: First Commands (3:00 - 5:00)

### Visual
- Terminal showing command execution
- Highlight successful output

### Script
"Great! Let's verify the installation:"

```bash
./bin/bos --version
```

"You should see the version number. Now let's explore the help:"

```bash
./bin/bos --help
```

"See all these commands? Don't worry, we'll cover the essential ones.

Let's check the system status:"

```bash
./bin/bos pulse --limit 5
```

"This shows the last 5 system events. The pulse command is like taking the system's heartbeat."

---

## Scene 5: Core Concepts (5:00 - 6:30)

### Visual
- Animated diagram showing layer architecture
- Text overlays explaining concepts

### Script
"Before going further, let's understand B-OS architecture:

[B-OS uses a 3-layer architecture]

- Layer 0: Z-Spore - The genome and constants
- Layer 1: Z-Microkernel - Routing and facades  
- Layer 2: D-Domains - Business logic organs

Think of it like a living organism - each organ has a specific function, and they communicate through the nervous system (BOS-URI protocol)."

---

## Scene 6: Running Examples (6:30 - 8:00)

### Visual
- Terminal running example code
- Split screen showing code and output

### Script
"Let's try a practical example. B-OS comes with several examples:"

```bash
cd docs/archive/legacy_20260428/examples/01-hello-world
python3 hello.py
```

"This demonstrates basic state management. The system stores a greeting and retrieves it.

Let's try another:"

```bash
cd ../02-cli-usage
./basic_commands.sh
```

"This shows common CLI commands you'll use daily."

---

## Scene 7: Documentation (8:00 - 9:00)

### Visual
- Browser showing documentation site
- Navigation through different sections

### Script
"When you need help, B-OS has comprehensive documentation:

[Show docs directory structure]

- docs/01-users/ - User guides
- docs/02-developers/ - Developer docs
- docs/03-operations/ - Operations guide

You can also access the documentation online at [URL]."

---

## Scene 8: Summary & Next Steps (9:00 - 10:00)

### Visual
- Quick recap slide
- Links and resources

### Script
"Let's recap what we learned:

✅ Installed B-OS from GitHub
✅ Set up Python environment
✅ Ran first commands
✅ Understood the architecture
✅ Tried example code

Your next steps:
1. Read the full Getting Started guide in docs/
2. Try the CLI tutorial
3. Build your first plugin

Thanks for watching! Subscribe for more B-OS tutorials."

---

## Production Notes

### Recording Checklist
- [ ] Test all commands beforehand
- [ ] Clear terminal history
- [ ] Set large font size (16pt+)
- [ ] Close unnecessary applications
- [ ] Record in quiet environment

### Post-Production
- [ ] Add intro/outro graphics
- [ ] Include captions
- [ ] Add zoom on important code
- [ ] Background music (low volume)
- [ ] Thumbnail image

### Resources
- GitHub: https://github.com/starlink-awaken/SharedBrain
- Docs: https://starlink-awaken.github.io/SharedBrain
- Issues: https://github.com/starlink-awaken/SharedBrain/issues
