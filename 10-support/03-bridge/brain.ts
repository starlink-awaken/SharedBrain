#!/usr/bin/env bun
import { parseArgs, join, dirname } from "util";
import { fileURLToPath } from "url";
import { spawn, ChildProcess } from "child_process";
import { join } from "path";
import { fileURLToPath } from "url";
import { join } from "path";
import { readFileSync } from "fs";

// ============================================================================
// TASK 3: AST/Compile Preflight Gate (Guardrail-Closure)
// ============================================================================

async function preflightCheck(command: string): Promise<void> {
    const PREFLIGHT_FLAG = process.env.GUARDRAIL_PREFLIGHT;
    const preflightEnabled = PREFLIGHT_FLAG !== "0";

    if (!preflightEnabled) {
        console.warn("\x1b[33m%s\x1b[0m", "⚠️ [Preflight] GUARDRAIL_PREFLIGHT=0 - skipping preflight check. Logging audit entry.");
        // Log bypass event
        if (process.env.SHAREDBRAIN_USER_ROLE) {
            console.log(`PREFLIGHT_BYPASS | Actor: ${process.env.SHAREDBRAIN_USER_ROLE} | Command: ${command} | TraceID: ${Date.now()}-${Math.random().toString(36).substr(2, 9)}`);
        }
        return;
    }

    // If command is a .ts file, try to compile it
    if (command.endsWith(".ts") || command.endsWith(".tsx")) {
        try {
            const fileToCheck = fileURLToPath(`file://${command}`);
            if (fileToCheck && fileToCheck.endsWith(".ts")) {
                // Attempt TypeScript compilation check using Bun
                const compileResult = await Bun.build({
                    entrypoints: [fileToCheck],
                    target: "node",
                    write: false,
                    logLevel: "silent"
                });
                
                if (compileResult.logs.length > 0 || compileResult.success !== true) {
                    const errorMsg = compileResult.logs.map((l: any) => l).join("\n");
                    console.error(`\x1b[31m%s\x1b[0m`, `❌ [Preflight] TypeScript compilation failed:\n${errorMsg}`);
                    console.error(`\x1b[31m%s\x1b[0m`, `Code: PREFLIGHT_COMPILE_FAILED`);
                    process.exit(1);
                }
                
                console.log(`\x1b[32m%s\x1b[0m`, `✓ [Preflight] TypeScript compilation successful for ${command}`);
            } catch (error) {
                console.error(`\x1b[31m%s\x1b[0m`, `⚠️ [Preflight] Could not compile TypeScript file: ${error}`);
                console.error(`\x1b[31m%s\x1b[0m`, `Code: PREFLIGHT_ERROR`);
                process.exit(1);
            }
        } else if (command.endsWith(".js")) {
        // For .js files, do a basic syntax check
        try {
            const fileToCheck = fileURLToPath(`file://${command}`);
            const code = readFileSync(fileToCheck, "utf-8");
            
            // Simple AST check - try to parse as JavaScript
            try {
                // This will throw SyntaxError if invalid
                Function(code.toString());
                
                console.log(`\x1b[32m%s\x1b[0m`, `✓ [Preflight] JavaScript syntax check passed for ${command}`);
            } catch (syntaxError) {
                console.error(`\x1b[31m%s\x1b[0m`, `❌ [Preflight] JavaScript syntax error:\n${syntaxError.message}`);
                console.error(`\x1b[31m%s\x1b[0m`, `Code: PREFLIGHT_SYNTAX_ERROR`);
                process.exit(1);
            }
        } catch (error) {
            console.error(`\x1b[31m%s\x1b[0m`, `⚠️ [Preflight] Could not read JavaScript file: ${error}`);
            console.error(`\x1b[31m%s\x1b[0m`, `Code: PREFLIGHT_ERROR`);
            process.exit(1);
        }
    } else {
        // For other commands (python scripts, etc.), just log pass-through
        console.log(`\x1b[32m%s\x1b[0m`, `✓ [Preflight] No compilation check needed for: ${command}`);
    }
}

// ============================================================================
// END AST/Compile Preflight Gate
// ============================================================================


/**
 * SharedBrain: Sovereign Binary Bridge (Zero-Footprint - Bun Version)
 * 
 * Purpose: Provides a standalone, environment-isolated entry point for ./brain.
 * 
 * Authority: 04-governance/03-standards/ils-specification.md
 */

import { parseArgs } from "util";
import { join, dirname } from "path";
import { fileURLToPath } from "url";
import { spawn } from "child_process";

const __dirname = dirname(fileURLToPath(import.meta.url));
// Robust: Derive ROOT_DIR from script location (not cwd)
// This works regardless of where ./brain is called from
const SCRIPT_DIR = join(__dirname);  // 10-support/03-bridge/
const ROOT_DIR = join(SCRIPT_DIR, "..", "..");  // SharedBrain/

/**
 * Connectivity Monitor (Bun Native)
 */
async function isOnline(): Promise<boolean> {
  try {
    const socket = await Bun.connect({
      hostname: "8.8.8.8",
      port: 53,
      socket: {
        data(socket, data) {},
        open(socket) { socket.end(); },
        error(socket, error) { },
      },
    });
    return true;
  } catch {
    return false;
  }
}

async function run() {
  console.log("\x1b[36m%s\x1b[0m", "🧠 SharedBrain Sovereign Bridge (Bun-Powered)");
  
  const online = await isOnline();
  if (!online) {
    console.warn("\x1b[33m%s\x1b[0m", "⚠️ OFFLINE MODE ACTIVE. Switching to local-first cache.");
  }

  const { values, positionals } = parseArgs({
    args: Bun.argv.slice(2),
    strict: false,
    allowPositionals: true
  });

  const command = positionals[0] || "status";
  const extraArgs = positionals.slice(1);

  // Special handling for relay command
  if (command === "relay") {
    const relayPath = join(ROOT_DIR, "08-infrastructure", "02-systems", "sovereign", "relay.py");
    console.log("\x1b[35m%s\x1b[0m", `📡 Starting Sovereign Relay: ${extraArgs[0] || "start"}...`);
    spawn("python3", [relayPath, ...extraArgs], {
      env: { ...process.env, PYTHONPATH: ROOT_DIR },
      stdio: "inherit"
    });
    return;
  }

  // Special handling for dashboard command
  if (command === "dashboard" || command === "面板" || command === "dash") {
    const dashboardPath = join(ROOT_DIR, "10-support", "03-bridge", "dashboard.ts");
    spawn("bun", [dashboardPath], {
      cwd: ROOT_DIR,
      stdio: "inherit"
    });
    return;
  }

  // 1. Mandatory Identity Hardening (ZK-PoA)
  const keyManagerPath = join(ROOT_DIR, "08-infrastructure", "02-systems", "sovereign", "key_manager.py");
  const handshake = await new Promise((resolve) => {
    const check = spawn("python3", [keyManagerPath, "verify-fingerprint"], {
      env: { ...process.env, PYTHONPATH: ROOT_DIR }
    });
    check.on("exit", (code) => resolve(code === 0));
  });

  if (!handshake && !process.env.SHAREDBRAIN_S4_SECRET) {
    console.error("\x1b[31m%s\x1b[0m", "🛑 SOVEREIGNTY BREACH: Hardware fingerprint mismatch. Access denied.");
    console.error("\x1b[31m%s\x1b[0m", "Run './brain whoami' to check alignment or set SHAREDBRAIN_S4_SECRET for dev override.");
    process.exit(1);
  }

  // 2. Dispatch to Python Implementation
  const pythonPath = process.env.PYTHONPATH || "";
  const newPythonPath = `${ROOT_DIR}:${join(ROOT_DIR, "04-governance", "03-standards")}:${join(ROOT_DIR, "08-infrastructure", "02-systems", "matrix")}:${pythonPath}`;

  const child = spawn("python3", [
    join(ROOT_DIR, "10-support", "03-bridge", "sharedbrain-interface.py"),
    command,
    ...extraArgs
  ], {
    env: {
      ...process.env,
      PYTHONPATH: newPythonPath,
      SHAREDBRAIN_ROOT: ROOT_DIR,
      SHAREDBRAIN_OFFLINE: online ? "0" : "1"
    },
    stdio: "inherit"
  });

  child.on("exit", (code) => {
    if (code !== 0) {
      console.error(`\x1b[31m%s\x1b[0m`, `❌ Command failed with exit code ${code}`);
      process.exit(code);
    }
  });
}

run();
