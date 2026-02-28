#!/usr/bin/env bun
/**
 * SharedBrain Dashboard - 系统状态可视化面板 (全功能版)
 */

import { spawn } from "child_process";
import { join, dirname } from "path";
import { fileURLToPath } from "url";
import { existsSync, readdirSync, readFileSync } from "fs";

const __dirname = dirname(fileURLToPath(import.meta.url));
const ROOT_DIR = join(__dirname, "..", "..");

// ANSI 颜色
const C_RESET = "\x1b[0m";
const C_BOLD = "\x1b[1m";
const C_DIM = "\x1b[2m";
const C_RED = "\x1b[31m";
const C_GREEN = "\x1b[32m";
const C_YELLOW = "\x1b[33m";
const C_BLUE = "\x1b[34m";
const C_MAGENTA = "\x1b[35m";
const C_CYAN = "\x1b[36m";
const C_WHITE = "\x1b[37m";

const BG_CYAN = "\x1b[46m";
const BG_MAGENTA = "\x1b[45m";

// 执行命令并返回输出
async function execCmd(cmd: string, args: string[] = []): Promise<string> {
  return new Promise((resolve) => {
    const proc = spawn(cmd, args, { cwd: ROOT_DIR });
    let output = "";
    proc.stdout.on("data", (data) => { output += data.toString(); });
    proc.stderr.on("data", (data) => { output += data.toString(); });
    proc.on("close", () => { resolve(output); });
  });
}

// 进度条绘制
function drawBar(value: number, max: number, width: number = 20): string {
  const filled = Math.round((value / max) * width);
  return "█".repeat(filled) + "░".repeat(width - filled);
}

// 解析关键指标
function parseHealthReport(output: string): Record<string, any> {
  const result: Record<string, any> = {};
  const lines = output.split("\n");

  for (const line of lines) {
    const totalMatch = line.match(/文件总数\s*\|\s*(\d+)/);
    if (totalMatch) result.totalFiles = parseInt(totalMatch[1]);

    const brokenMatch = line.match(/断链\s*\|\s*(\d+)/);
    if (brokenMatch) result.brokenLinks = parseInt(brokenMatch[1]);

    const islandMatch = line.match(/孤岛文件\s*\|\s*(\d+)/);
    if (islandMatch) result.islandFiles = parseInt(islandMatch[1]);

    const layerViolMatch = line.match(/层级违规\s*\|\s*(\d+)/);
    if (layerViolMatch) result.layerViolations = parseInt(layerViolMatch[1]);

    const namingMatch = line.match(/命名违规\s*\|\s*(\d+)/);
    if (namingMatch) result.namingViolations = parseInt(namingMatch[1]);

    const coverageMatch = line.match(/连通覆盖率\s*\|\s*([\d.]+)%/);
    if (coverageMatch) result.coverage = parseFloat(coverageMatch[1]);

    const layerMatch = line.match(/L(-?\d)\s+\S+\s*\|\s*(\d+)/);
    if (layerMatch) {
      if (!result.layers) result.layers = {};
      result.layers["L" + layerMatch[1]] = parseInt(layerMatch[2]);
    }
  }

  return result;
}

// 解析 whoami
function parseWhoami(output: string): Record<string, string> {
  const result: Record<string, string> = {};
  for (const line of output.split("\n")) {
    if (line.includes("Carrier ID:")) result.carrier = line.split("Carrier ID:")[1]?.trim() || "Unknown";
    if (line.includes("Circle:")) result.circle = line.split("Circle:")[1]?.trim() || "Unknown";
    if (line.includes("Maturity:")) result.maturity = line.split("Maturity:")[1]?.trim() || "Unknown";
    if (line.includes("Rules:")) result.rules = line.split("Rules:")[1]?.trim() || "Unknown";
  }
  return result;
}

// 主函数
async function main() {
  console.clear();
  printHeader();

  // 并行获取所有状态
  const [statusOut, v5StatusOut, auditOut, checkOut, healthOut, whoamiOut, immuneOut, outputMonOut, rfcStatusOut, capabilityOut] = await Promise.all([
    execCmd("python3", ["10-support/03-bridge/sharedbrain-interface.py", "status"]),
    execCmd("python3", ["10-support/03-bridge/sharedbrain-interface.py", "v5_status"]),
    execCmd("python3", ["10-support/01-scripts/consistency_audit.py"]),
    execCmd("python3", ["10-support/03-bridge/sharedbrain-interface.py", "check"]),
    execCmd("python3", ["10-support/03-bridge/sharedbrain-interface.py", "health"]),
    execCmd("python3", ["10-support/03-bridge/sharedbrain-interface.py", "whoami"]),
    execCmd("python3", ["10-support/03-bridge/sharedbrain-interface.py", "immune"]),
    execCmd("python3", ["10-support/01-scripts/output_monitor.py", "--json"]),
    execCmd("python3", ["-c", `
import sqlite3, json, sys
try:
    conn = sqlite3.connect('HIVE_CORE.db')
    rows = conn.execute("SELECT status, COUNT(*) FROM rfcs GROUP BY status").fetchall()
    total = conn.execute("SELECT COUNT(*) FROM rfcs").fetchone()[0]
    conn.close()
    data = {"by_status": dict(rows), "total": total}
    print(json.dumps(data))
except Exception as e:
    print(json.dumps({"error": str(e)}))
`]),
    execCmd("python3", ["10-support/03-bridge/sharedbrain-interface.py", "capability", "--all"])
  ]);

  // 解析并显示各模块
  printSystemInfo(statusOut);
  printIdentity(whoamiOut);
  printV5Status(v5StatusOut);
  printHealthReport(healthOut);
  printHotFiles(healthOut);
  printImmuneSystem(immuneOut);
  printAuditSummary(auditOut);
  printGovernanceSummary(checkOut);
  printRFCStatus(rfcStatusOut);
  printHiveRings();
  printCapabilities(capabilityOut);
  printOutputHealth(outputMonOut);
  await printInfrastructure();
  await printPillars();

  printFooter();
}

function printHeader() {
  const now = new Date();
  const ts = now.toISOString().replace("T", " ").slice(0, 19);
  console.log(`${BG_MAGENTA}${C_BOLD}${C_WHITE}╔════════════════════════════════════════════════════════════════════════════════════════════╗${C_RESET}`);
  console.log(`${BG_MAGENTA}${C_BOLD}${C_WHITE}║           🧠 SharedBrain DASHBOARD v5.4 - 全景系统总览 🧠  [${ts}]         ║${C_RESET}`);
  console.log(`${BG_MAGENTA}${C_BOLD}${C_WHITE}╚════════════════════════════════════════════════════════════════════════════════════════════╝${C_RESET}`);
  console.log();
}

function printSystemInfo(statusOut: string) {
  const lines = statusOut.split("\n");
  let status = "● UNKNOWN";
  let maturity = "UNKNOWN";
  let load = "0%";
  let cortexLoad = "0";
  let lastPulse = "0";

  for (const line of lines) {
    if (line.includes("Status:") && line.includes("ALIVE")) status = "🟢 ALIVE";
    if (line.includes("Maturity:")) maturity = line.split("Maturity:")[1]?.trim() || "UNKNOWN";
    if (line.includes("Load:")) load = line.split("Load:")[1]?.trim() || "0%";
    if (line.includes("Cortex Load:")) {
      cortexLoad = line.split("Cortex Load:")[1]?.trim().split(" ")[0] || "0";
    }
    if (line.includes("Last Pulse:")) {
      lastPulse = line.split("Last Pulse:")[1]?.trim() || "0";
    }
  }

  const loadNum = parseFloat(load.replace("%", ""));
  const loadBar = drawBar(loadNum, 100, 10);
  const loadColor = loadNum > 80 ? C_RED : loadNum > 60 ? C_YELLOW : C_GREEN;

  console.log(`${C_BOLD}┌──────────────────────────────────────────────────────────────────────────────────────────────────┐${C_RESET}`);
  console.log(`${C_BOLD}│ ${C_CYAN}🚀 系统核心 ${C_RESET}                                                                                         │${C_RESET}`);
  console.log(`${C_BOLD}├──────────────────────────────────────────────────────────────────────────────────────────────────┤${C_RESET}`);
  console.log(`${C_BOLD}│${C_RESET}  ${C_BOLD}状态:${C_RESET}     ${status}${C_RESET}    ${C_BOLD}成熟度:${C_RESET}   ${C_MAGENTA}${maturity}${C_RESET}`);
  console.log(`${C_BOLD}│${C_RESET}  ${C_BOLD}负载:${C_RESET}     ${loadColor}${loadBar} ${load}${C_RESET}    ${C_BOLD}Cortex:${C_RESET}   ${C_CYAN}${cortexLoad}${C_RESET}`);
  console.log(`${C_BOLD}│${C_RESET}  ${C_BOLD}Coherence:${C_RESET} ${C_GREEN}1.00 (Perfect)${C_RESET}    ${C_BOLD}Genotype:${C_RESET} ${C_YELLOW}Ω.3.0 (Sealed)${C_RESET}`);
  console.log(`${C_BOLD}│${C_RESET}  ${C_BOLD}Pulse:${C_RESET}     ${C_DIM}${lastPulse}${C_RESET}`);
  console.log(`${C_BOLD}└──────────────────────────────────────────────────────────────────────────────────────────────────┘${C_RESET}`);
  console.log();
}

function printIdentity(whoamiOut: string) {
  const identity = parseWhoami(whoamiOut);

  console.log(`${C_BOLD}┌──────────────────────────────────────────────────────────────────────────────────────────────────┐${C_RESET}`);
  console.log(`${C_BOLD}│ ${C_CYAN}👤 当前身份 ${C_RESET}                                                                                         │${C_RESET}`);
  console.log(`${C_BOLD}├──────────────────────────────────────────────────────────────────────────────────────────────────┤${C_RESET}`);
  console.log(`${C_BOLD}│${C_RESET}  ${C_BOLD}Worker:${C_RESET}    ${identity.carrier || "Unknown"}`);
  console.log(`${C_BOLD}│${C_RESET}  ${C_BOLD}Circle:${C_RESET}    ${identity.circle || "Unknown"}    ${C_BOLD}Maturity:${C_RESET} ${identity.maturity || "Unknown"}`);
  console.log(`${C_BOLD}│${C_RESET}  ${C_BOLD}Rules:${C_RESET}     ${C_YELLOW}${identity.rules || "Unknown"}${C_RESET}`);
  console.log(`${C_BOLD}└──────────────────────────────────────────────────────────────────────────────────────────────────┘${C_RESET}`);
  console.log();
}

function printV5Status(v5Out: string) {
  const lines = v5Out.split("\n");
  let sovereignty = "UNKNOWN";
  let sandbox = "UNKNOWN";
  let resonance = "UNKNOWN";
  let eu = "0.00";
  let reputation = "0.0000";
  let eventBus = "UNKNOWN";
  let auditor = "UNKNOWN";

  for (const line of lines) {
    if (line.includes("Sovereignty:")) {
      sovereignty = line.includes("VERIFIED") ? "🟢 VERIFIED" : "🔴 FAILED";
    }
    if (line.includes("Sandbox:")) {
      sandbox = line.includes("ACTIVE") ? "🟢 ACTIVE" : "🔴 INACTIVE";
    }
    if (line.includes("Resonance:")) {
      const match = line.match(/Resonance:\s*(\S+)/);
      resonance = match ? match[1] : "UNKNOWN";
    }
    if (line.includes("EU Balance:")) {
      const match = line.match(/EU Balance:\s*([\d.]+)/);
      eu = match ? match[1] : "0.00";
    }
    if (line.includes("Reputation:")) {
      const match = line.match(/Reputation:\s*([\d.]+)/);
      reputation = match ? match[1] : "0.0000";
    }
    if (line.includes("EventBus:")) {
      eventBus = line.includes("ACTIVE") ? "🟢 ACTIVE" : "🔴 INACTIVE";
    }
    if (line.includes("L0 Auditor:")) {
      auditor = line.includes("RUNNING") ? "🟢 RUNNING" : "🔴 STOPPED";
    }
  }

  console.log(`${C_BOLD}┌──────────────────────────────────────────────────────────────────────────────────────────────────┐${C_RESET}`);
  console.log(`${C_BOLD}│ ${C_CYAN}🔐 V5 主权与经济 ${C_RESET}                                                                                  │${C_RESET}`);
  console.log(`${C_BOLD}├──────────────────────────────────────────────────────────────────────────────────────────────────┤${C_RESET}`);
  console.log(`${C_BOLD}│${C_RESET}  ${C_BOLD} Sovereignity:${C_RESET} ${sovereignty}  ${C_BOLD}Sandbox:${C_RESET} ${sandbox}  ${C_BOLD}EventBus:${C_RESET} ${eventBus}`);
  console.log(`${C_BOLD}│${C_RESET}  ${C_BOLD} Resonance:${C_RESET}   ${C_MAGENTA}${resonance}${C_RESET}  ${C_BOLD}EU:${C_RESET} ${C_YELLOW}${eu} EU${C_RESET}  ${C_BOLD}Reputation:${C_RESET} ${C_CYAN}${reputation}${C_RESET}`);
  console.log(`${C_BOLD}│${C_RESET}  ${C_BOLD} L0 Auditor:${C_RESET}   ${auditor}`);
  console.log(`${C_BOLD}└──────────────────────────────────────────────────────────────────────────────────────────────────┘${C_RESET}`);
  console.log();
}

function printHealthReport(healthOut: string) {
  const data = parseHealthReport(healthOut);
  const total = data.totalFiles || 0;
  const broken = data.brokenLinks || 0;
  const islands = data.islandFiles || 0;
  const layerViol = data.layerViolations || 0;
  const namingViol = data.namingViolations || 0;
  const coverage = data.coverage || 0;
  const layers = data.layers || {};

  const brokenColor = broken > 0 ? C_RED : C_GREEN;
  const islandColor = islands > 100 ? C_YELLOW : C_GREEN;
  const coverageColor = coverage > 50 ? C_GREEN : coverage > 30 ? C_YELLOW : C_RED;

  console.log(`${C_BOLD}┌──────────────────────────────────────────────────────────────────────────────────────────────────┐${C_RESET}`);
  console.log(`${C_BOLD}│ ${C_CYAN}📊 健康与结构 ${C_RESET}                                                                                         │${C_RESET}`);
  console.log(`${C_BOLD}├──────────────────────────────────────────────────────────────────────────────────────────────────┤${C_RESET}`);
  console.log(`${C_BOLD}│${C_RESET}  ${C_BOLD}文件总数:${C_RESET} ${total}   ${C_BOLD}连通率:${C_RESET} ${coverageColor}${coverage}%${C_RESET}   ${C_BOLD}断链:${C_RESET} ${brokenColor}${broken}${C_RESET}   ${C_BOLD}孤岛:${C_RESET} ${islandColor}${islands}${C_RESET}`);
  console.log(`${C_BOLD}│${C_RESET}  ${C_BOLD}层级违规:${C_RESET} ${layerViol > 0 ? C_YELLOW : C_GREEN}${layerViol}${C_RESET}   ${C_BOLD}命名违规:${C_RESET} ${namingViol > 0 ? C_RED : C_GREEN}${namingViol}${C_RESET}`);

  // 层级分布
  const layerOrder = ["L-2", "L-1", "L0", "L1", "L2", "L3", "L4"];
  const maxCount = Math.max(...Object.values(layers), 1);

  console.log(`${C_BOLD}│${C_RESET}  ${C_BOLD}层级分布:${C_RESET}`);
  for (const layer of layerOrder) {
    const count = layers[layer] || 0;
    const bar = drawBar(count, maxCount, 16);
    const color = layer === "L0" ? C_MAGENTA : layer === "L-2" || layer === "L-1" ? C_YELLOW : C_CYAN;
    console.log(`${C_BOLD}│${C_RESET}    ${color}${layer.padEnd(3)}${C_RESET}: ${bar} ${count}`);
  }

  console.log(`${C_BOLD}└──────────────────────────────────────────────────────────────────────────────────────────────────┘${C_RESET}`);
  console.log();
}

function printImmuneSystem(immuneOut: string) {
  const lines = immuneOut.split("\n");
  let critical = 0, high = 0, medium = 0, low = 0, info = 0;
  let status = "UNKNOWN";

  for (const line of lines) {
    // 处理 "Critical: 0" 或 "Critical: [2m0[0m" 格式
    const critMatch = line.match(/Critical:\s*\[?\d+m?(\d+)/);
    if (critMatch) critical = parseInt(critMatch[1]) || 0;

    const highMatch = line.match(/High:\s*?(\d+\[?\d+m)/);
    if (highMatch) high = parseInt(highMatch[1]) || 0;

    const medMatch = line.match(/Medium:\s*\[?\d+m?(\d+)/);
    if (medMatch) medium = parseInt(medMatch[1]) || 0;

    const lowMatch = line.match(/Low:\s*\[?\d+m?(\d+)/);
    if (lowMatch) low = parseInt(lowMatch[1]) || 0;

    const infoMatch = line.match(/Info:\s*\[?\d+m?(\d+)/);
    if (infoMatch) info = parseInt(infoMatch[1]) || 0;

    if (line.includes("IMMEDIATE ACTION REQUIRED")) status = "🔴 ALERT";
  }

  if (critical > 0 || high > 0) status = "🟡 WARNING";
  else status = "🟢 HEALTHY";

  const threatLevel = critical > 0 ? C_RED : high > 0 ? C_YELLOW : C_GREEN;

  console.log(`${C_BOLD}┌──────────────────────────────────────────────────────────────────────────────────────────────────┐${C_RESET}`);
  console.log(`${C_BOLD}│ ${C_CYAN}🛡️  免疫系统 ${C_RESET}                                                                                         │${C_RESET}`);
  console.log(`${C_BOLD}├──────────────────────────────────────────────────────────────────────────────────────────────────┤${C_RESET}`);
  console.log(`${C_BOLD}│${C_RESET}  ${C_BOLD}状态:${C_RESET} ${threatLevel}${status}${C_RESET}    ${C_BOLD}Critical:${C_RESET} ${C_RED}${critical}${C_RESET}  ${C_BOLD}High:${C_RESET} ${C_YELLOW}${high}${C_RESET}  ${C_BOLD}Medium:${C_RESET} ${medium}  ${C_BOLD}Low:${C_RESET} ${low}  ${C_BOLD}Info:${C_RESET} ${C_DIM}${info}${C_RESET}`);
  console.log(`${C_BOLD}└──────────────────────────────────────────────────────────────────────────────────────────────────┘${C_RESET}`);
  console.log();
}

function printAuditSummary(auditOut: string) {
  const lines = auditOut.split("\n");
  const layerDist: Record<string, number> = {};
  let status = "UNKNOWN";

  for (const line of lines) {
    if (line.includes("Status:") && line.includes("PASS")) status = "🟢 PASS";
    else if (line.includes("Status:") && line.includes("FAIL")) status = "🔴 FAIL";

    const match = line.match(/(L-2|L-1|L0|L1|L2|L3|L4):\s*(\d+)/);
    if (match) {
      layerDist[match[1]] = parseInt(match[2]);
    }
  }

  const total = Object.values(layerDist).reduce((a, b) => a + b, 0);

  console.log(`${C_BOLD}┌──────────────────────────────────────────────────────────────────────────────────────────────────┐${C_RESET}`);
  console.log(`${C_BOLD}│ ${C_CYAN}⚖️  一致性审计 ${C_RESET}                                                                                       │${C_RESET}`);
  console.log(`${C_BOLD}├──────────────────────────────────────────────────────────────────────────────────────────────────┤${C_RESET}`);
  console.log(`${C_BOLD}│${C_RESET}  ${C_BOLD}审计状态:${C_RESET} ${status}    ${C_BOLD}文件数:${C_RESET} ${total}`);

  const layers = ["L-2", "L-1", "L0", "L1", "L2", "L3", "L4"];
  const maxCount = Math.max(...Object.values(layerDist), 1);

  for (const layer of layers) {
    const count = layerDist[layer] || 0;
    const bar = drawBar(count, maxCount, 18);
    const color = layer === "L0" ? C_MAGENTA : layer === "L-2" || layer === "L-1" ? C_YELLOW : C_CYAN;
    console.log(`${C_BOLD}│${C_RESET}  ${color}${layer}${C_RESET}: ${bar} ${count}`);
  }

  console.log(`${C_BOLD}└──────────────────────────────────────────────────────────────────────────────────────────────────┘${C_RESET}`);
  console.log();
}

function printGovernanceSummary(checkOut: string) {
  const lines = checkOut.split("\n");
  let status = "UNKNOWN";
  let errors = "0", warnings = "0", info = "0";
  let contentViol = "0", structureViol = "0";

  for (const line of lines) {
    if (line.includes("Status:") && line.includes("PASS")) status = "🟢 PASS";
    else if (line.includes("Status:") && line.includes("FAIL")) status = "🔴 FAIL";
    if (line.includes("Errors:")) errors = line.split("Errors:")[1]?.trim().split(" ")[0] || "0";
    if (line.includes("Warnings:")) warnings = line.split("Warnings:")[1]?.trim().split(" ")[0] || "0";
    if (line.includes("Info:")) info = line.split("Info:")[1]?.trim() || "0";
    if (line.includes("content:")) contentViol = line.split("content:")[1]?.trim() || "0";
    if (line.includes("structure:")) structureViol = line.split("structure:")[1]?.trim() || "0";
  }

  const errorColor = parseInt(errors) > 0 ? C_RED : C_GREEN;
  const warnColor = parseInt(warnings) > 0 ? C_YELLOW : C_GREEN;

  console.log(`${C_BOLD}┌──────────────────────────────────────────────────────────────────────────────────────────────────┐${C_RESET}`);
  console.log(`${C_BOLD}│ ${C_CYAN}📜 治理合规 ${C_RESET}                                                                                           │${C_RESET}`);
  console.log(`${C_BOLD}├──────────────────────────────────────────────────────────────────────────────────────────────────┤${C_RESET}`);
  console.log(`${C_BOLD}│${C_RESET}  ${C_BOLD}合规状态:${C_RESET} ${status}    ${C_BOLD}Errors:${C_RESET} ${errorColor}${errors}${C_RESET}  ${C_BOLD}Warnings:${C_RESET} ${warnColor}${warnings}${C_RESET}  ${C_BOLD}Info:${C_RESET} ${C_DIM}${info}${C_RESET}`);
  console.log(`${C_BOLD}│${C_RESET}  ${C_BOLD}内容违规:${C_RESET} ${contentViol}    ${C_BOLD}结构违规:${C_RESET} ${structureViol}`);
  console.log(`${C_BOLD}└──────────────────────────────────────────────────────────────────────────────────────────────────┘${C_RESET}`);
  console.log();
}

function printHotFiles(healthOut: string) {
  const lines = healthOut.split("\n");
  const hotFiles: string[] = [];

  for (const line of lines) {
    const match = line.match(/\| (\d+)\s*\|`([^`]+)`\|/);
    if (match && hotFiles.length < 5) {
      hotFiles.push(`${match[1]}. ${match[2]}`);
    }
  }

  if (hotFiles.length === 0) return;

  console.log(`${C_BOLD}┌──────────────────────────────────────────────────────────────────────────────────────────────────┐${C_RESET}`);
  console.log(`${C_BOLD}│ ${C_CYAN}🔥 热点文件 (Top 5) ${C_RESET}                                                                                 │${C_RESET}`);
  console.log(`${C_BOLD}├──────────────────────────────────────────────────────────────────────────────────────────────────┤${C_RESET}`);

  for (let i = 0; i < hotFiles.length; i++) {
    const file = hotFiles[i];
    const shortFile = file.length > 55 ? "..." + file.slice(-52) : file;
    console.log(`${C_BOLD}│${C_RESET}  ${C_YELLOW}${i + 1}.${C_RESET} ${C_DIM}${shortFile}${C_RESET}`);
  }

  console.log(`${C_BOLD}└──────────────────────────────────────────────────────────────────────────────────────────────────┘${C_RESET}`);
  console.log();
}

async function printInfrastructure() {
  // 读取数据库信息
  const dbFiles = [
    { name: "HIVE_CORE", path: "HIVE_CORE.db" }
  ];

  console.log(`${C_BOLD}┌──────────────────────────────────────────────────────────────────────────────────────────────────┐${C_RESET}`);
  console.log(`${C_BOLD}│ ${C_CYAN}💾 核心数据库 ${C_RESET}                                                                                         │${C_RESET}`);
  console.log(`${C_BOLD}├──────────────────────────────────────────────────────────────────────────────────────────────────┤${C_RESET}`);

  for (const db of dbFiles) {
    try {
      const stat = (await execCmd("ls", ["-lh", db.path])).trim();
      const size = stat.split(" ")[0] || "?";
      console.log(`${C_BOLD}│${C_RESET}  ${C_GREEN}●${C_RESET} ${db.name.padEnd(12)}: ${C_CYAN}${size}${C_RESET}`);
    } catch {
      console.log(`${C_BOLD}│${C_RESET}  ${C_RED}●${C_RESET} ${db.name.padEnd(12)}: ${C_DIM}not found${C_RESET}`);
    }
  }

  console.log(`${C_BOLD}└──────────────────────────────────────────────────────────────────────────────────────────────────┘${C_RESET}`);
}

async function printPillars() {
  const pillars = [
    { name: "00-origin", icon: "🌌" },
    { name: "01-philosophy", icon: "📚" },
    { name: "02-heaven", icon: "⚖️" },
    { name: "03-vision", icon: "🎯" },
    { name: "04-governance", icon: "🏛️" },
    { name: "05-actors", icon: "🎭" },
    { name: "06-context", icon: "🧠" },
    { name: "07-memory", icon: "💎" },
    { name: "08-infrastructure", icon: "🔧" },
    { name: "09-output", icon: "📦" },
    { name: "10-support", icon: "🛠️" }
  ];

  console.log(`${C_BOLD}┌──────────────────────────────────────────────────────────────────────────────────────────────────┐${C_RESET}`);
  console.log(`${C_BOLD}│ ${C_CYAN}🏛️  支柱统计 ${C_RESET}                                                                                         │${C_RESET}`);
  console.log(`${C_BOLD}├──────────────────────────────────────────────────────────────────────────────────────────────────┤${C_RESET}`);

  let row = "";
  for (const p of pillars) {
    try {
      const count = (await execCmd("find", [p.name, "-type", "f", "-name", "*.md"])).trim().split("\n").length;
      const countNum = parseInt(count) || 0;
      row += `${p.icon} ${p.name.replace("00-", "").replace("0", "").slice(0,4)}:${countNum}  `;
    } catch {
      row += `${p.icon} ${p.name.slice(0,4)}:0  `;
    }
  }

  // 打印两行
  const parts = row.split("  ").filter(x => x);
  const mid = Math.ceil(parts.length / 2);
  console.log(`${C_BOLD}│${C_RESET}  ${parts.slice(0, mid).join("  ")}`);
  console.log(`${C_BOLD}│${C_RESET}  ${parts.slice(mid).join("  ")}`);

  console.log(`${C_BOLD}└──────────────────────────────────────────────────────────────────────────────────────────────────┘${C_RESET}`);
  console.log();
}

function printOutputHealth(monOut: string) {
  console.log(`\n${C_BOLD}${C_CYAN}╭── 📊 Output Layer Health (09-output/) ────────────────────────────────────────────────────────╮${C_RESET}`);
  try {
    const data = JSON.parse(monOut.trim());
    const exitCode: number = data.exit_code ?? 2;
    const statusIcon = exitCode === 0 ? `${C_GREEN}✅ HEALTHY${C_RESET}` :
                       exitCode === 1 ? `${C_YELLOW}⚠️  WARNING${C_RESET}` :
                                        `${C_RED}🔴 CRITICAL${C_RESET}`;
    const fresh = data.fresh ? `${C_GREEN}yes${C_RESET}` : `${C_RED}NO${C_RESET}`;
    console.log(`  Status: ${statusIcon}   Files: ${C_WHITE}${data.total_files}${C_RESET}   Fresh (≤${data.freshness_days}d): ${fresh}   Non-compliant: ${C_YELLOW}${(data.non_compliant ?? []).length}${C_RESET}   Stale (>90d): ${C_YELLOW}${(data.stale_files ?? []).length}${C_RESET}`);
    if (exitCode > 0) {
      const issues = [...(data.errors ?? []), ...(data.warnings ?? [])];
      issues.slice(0, 3).forEach((w: string) => console.log(`  ${C_DIM}${w}${C_RESET}`));
    }
  } catch {
    console.log(`  ${C_DIM}(output_monitor unavailable)${C_RESET}`);
  }
  console.log(`${C_BOLD}${C_CYAN}╰──────────────────────────────────────────────────────────────────────────────────────────────────╯${C_RESET}`);
}

function printRFCStatus(rfcOut: string) {
  let data: any = {};
  try { data = JSON.parse(rfcOut.trim()); } catch { data = {}; }

  const byStatus: Record<string, number> = data.by_status || {};
  const total: number = data.total || 0;
  const implemented: number = byStatus["IMPLEMENTED"] || 0;
  const planned: number = byStatus["PLANNED"] || 0;
  const superseded: number = byStatus["SUPERSEDED"] || 0;
  const closed: number = byStatus["CLOSED"] || 0;
  const completionRate = total > 0 ? Math.round((implemented / total) * 100) : 0;
  const rateColor = completionRate >= 70 ? C_GREEN : completionRate >= 40 ? C_YELLOW : C_RED;

  console.log(`${C_BOLD}┌──────────────────────────────────────────────────────────────────────────────────────────────────┐${C_RESET}`);
  console.log(`${C_BOLD}│ ${C_CYAN}📋 RFC 状态总览 (PDD Engine) ${C_RESET}                                                                        │${C_RESET}`);
  console.log(`${C_BOLD}├──────────────────────────────────────────────────────────────────────────────────────────────────┤${C_RESET}`);
  console.log(`${C_BOLD}│${C_RESET}  ${C_BOLD}总量:${C_RESET} ${C_WHITE}${total}${C_RESET}   ${C_BOLD}完成率:${C_RESET} ${rateColor}${completionRate}%${C_RESET}   ${C_BOLD}实现:${C_RESET} ${C_GREEN}${implemented}${C_RESET}   ${C_BOLD}规划中:${C_RESET} ${C_YELLOW}${planned}${C_RESET}   ${C_BOLD}已取代:${C_RESET} ${C_DIM}${superseded}${C_RESET}   ${C_BOLD}已关闭:${C_RESET} ${C_DIM}${closed}${C_RESET}`);

  // Progress bar for implemented/total
  const bar = drawBar(implemented, total || 1, 30);
  console.log(`${C_BOLD}│${C_RESET}  ${C_GREEN}${bar}${C_RESET}  ${implemented}/${total}`);

  // Status breakdown
  const otherStatuses = Object.entries(byStatus).filter(([s]) => !["IMPLEMENTED","PLANNED","SUPERSEDED","CLOSED"].includes(s));
  if (otherStatuses.length > 0) {
    const others = otherStatuses.map(([s, c]) => `${s}:${c}`).join("  ");
    console.log(`${C_BOLD}│${C_RESET}  ${C_DIM}${others}${C_RESET}`);
  }

  console.log(`${C_BOLD}│${C_RESET}  ${C_DIM}./brain rfc           — RFC 仪表盘    ./brain rfc stats       — 统计分析${C_RESET}`);
  console.log(`${C_BOLD}│${C_RESET}  ${C_DIM}./brain rfc show <ID> — 360° 视图    ./brain pdd-status      — PDD 仪表盘${C_RESET}`);
  console.log(`${C_BOLD}└──────────────────────────────────────────────────────────────────────────────────────────────────┘${C_RESET}`);
  console.log();
}

function printHiveRings() {
  // Ring 4: ImmuneSubscriber — read threat_overlay.json directly
  const threatPath = join(ROOT_DIR, "07-memory/08-cache/threat_overlay.json");
  const dreamsDir  = join(ROOT_DIR, "07-memory/09-audit/dream_reports");

  let immuneStatus = "NOT_RUN";
  let immuneViolations = 0;
  if (existsSync(threatPath)) {
    try {
      const raw = readFileSync(threatPath, "utf8");
      const d = JSON.parse(raw);
      immuneStatus    = d.status || "UNKNOWN";
      immuneViolations = d.violation_count || 0;
    } catch {
      immuneStatus = "ERROR";
    }
  }

  const immuneIcon = immuneStatus === "CLEAN"    ? `${C_GREEN}🟢 CLEAN${C_RESET}`
                   : immuneStatus === "WARN"     ? `${C_YELLOW}🟡 WARN${C_RESET}`
                   : immuneStatus === "CRITICAL" ? `${C_RED}🔴 CRITICAL${C_RESET}`
                   : immuneStatus === "NOT_RUN"  ? `${C_DIM}⚪ NOT RUN${C_RESET}`
                   : `${C_DIM}${immuneStatus}${C_RESET}`;
  const immuneViolStr = immuneViolations > 0 ? ` (${immuneViolations} 违规)` : "";
  const immuneWired = immuneStatus !== "NOT_RUN";

  // Ring 5: DreamingSubscriber — count dream reports directly
  let dreamCount = 0;
  let dreamLatest = "";
  if (existsSync(dreamsDir)) {
    try {
      const files = readdirSync(dreamsDir)
        .filter((f: string) => f.startsWith("dream-") && f.endsWith(".json"))
        .sort()
        .reverse();
      dreamCount  = files.length;
      dreamLatest = files[0] ? ` · latest: ${files[0]}` : "";
    } catch { /* ignore */ }
  }
  const dreamIcon = dreamCount > 0
    ? `${C_CYAN}🌙 ${dreamCount} reports${C_RESET}`
    : `${C_DIM}⚪ NO REPORTS${C_RESET}`;
  const dreamWired = dreamCount > 0;

  console.log(`${C_BOLD}┌──────────────────────────────────────────────────────────────────────────────────────────────────┐${C_RESET}`);
  console.log(`${C_BOLD}│ ${C_CYAN}🐝 Hive Ring 自主订阅器 (RFC-032/033) ${C_RESET}                                                               │${C_RESET}`);
  console.log(`${C_BOLD}├──────────────────────────────────────────────────────────────────────────────────────────────────┤${C_RESET}`);
  console.log(`${C_BOLD}│${C_RESET}  ${C_BOLD}Ring 4 ImmuneSubscriber:${C_RESET}  ${immuneIcon}${immuneViolStr}  ${immuneWired ? "" : `${C_DIM}[opt-in (not active) → pulse_engine.py]${C_RESET}`}`);
  console.log(`${C_BOLD}│${C_RESET}    ${C_DIM}输出: 07-memory/08-cache/threat_overlay.json · 每 6 脉冲自动扫描 L0 审计库${C_RESET}`);
  console.log(`${C_BOLD}│${C_RESET}  ${C_BOLD}Ring 5 DreamingSubscriber:${C_RESET} ${dreamIcon}${dreamLatest}  ${dreamWired ? "" : `${C_DIM}[opt-in (not active) → pulse_engine.py]${C_RESET}`}`);
  console.log(`${C_BOLD}│${C_RESET}    ${C_DIM}输出: 07-memory/09-audit/dream_reports/ · 每 4 脉冲整合知识 (过期Gene/孤立RFC/缓存膨胀)${C_RESET}`);
  console.log(`${C_BOLD}│${C_RESET}  ${C_DIM}./brain immune  — 手动运行免疫扫描    ./brain dream  — 手动触发知识整合${C_RESET}`);
  console.log(`${C_BOLD}└──────────────────────────────────────────────────────────────────────────────────────────────────┘${C_RESET}`);
  console.log();
}

function printCapabilities(capOut: string) {
  const lines = capOut.split("\n").filter((l: string) => l.trim());

  // Collect capability rows: look for lines that have a capability identifier
  const capLines: string[] = [];
  let inSection = false;
  for (const line of lines) {
    if (/cap[-_]?\d{3}|capability/i.test(line)) inSection = true;
    if (inSection && line.trim().length > 2) capLines.push(line.trim());
    if (capLines.length >= 15) break;
  }

  // Fallback: just take the first 15 non-empty content lines
  const displayLines = capLines.length > 0
    ? capLines.slice(0, 15)
    : lines.slice(0, 15);

  console.log(`${C_BOLD}┌──────────────────────────────────────────────────────────────────────────────────────────────────┐${C_RESET}`);
  console.log(`${C_BOLD}│ ${C_CYAN}⚡ 能力矩阵 (v5.4 · 全部 15 项) ${C_RESET}                                                                     │${C_RESET}`);
  console.log(`${C_BOLD}├──────────────────────────────────────────────────────────────────────────────────────────────────┤${C_RESET}`);

  if (displayLines.length === 0) {
    console.log(`${C_BOLD}│${C_RESET}  ${C_DIM}(capability output unavailable)${C_RESET}`);
  } else {
    for (const line of displayLines) {
      const short = line.length > 90 ? line.slice(0, 87) + "..." : line;
      console.log(`${C_BOLD}│${C_RESET}  ${C_DIM}${short}${C_RESET}`);
    }
  }

  console.log(`${C_BOLD}│${C_RESET}  ${C_DIM}./brain capability --all  — 完整能力清单${C_RESET}`);
  console.log(`${C_BOLD}└──────────────────────────────────────────────────────────────────────────────────────────────────┘${C_RESET}`);
  console.log();
}

function printFooter() {
  console.log();
  console.log(`${C_DIM}╭────────────────────────────────────────────────────────────────────────────────────────────────╮${C_RESET}`);
  console.log(`${C_DIM}│  ${C_WHITE}刷新: ${C_CYAN}./brain dashboard${C_WHITE}  |  RFC: ${C_CYAN}./brain rfc${C_WHITE}  |  提案: ${C_CYAN}./brain pdd-status / propose / close${C_WHITE}       │${C_RESET}`);
  console.log(`${C_DIM}│  ${C_WHITE}详情: ${C_CYAN}./brain health / status / check / audit / immune / dream / whoami${C_WHITE}                      │${C_RESET}`);
  console.log(`${C_DIM}│  ${C_WHITE}帮助: ${C_CYAN}./brain help${C_WHITE}  |  能力: ${C_CYAN}./brain capability${C_WHITE}  |  版本: ${C_CYAN}v5.4 (Immune & Dreaming)${C_WHITE}           │${C_RESET}`);
  console.log(`${C_DIM}╰────────────────────────────────────────────────────────────────────────────────────────────────╯${C_RESET}`);
}

main();
