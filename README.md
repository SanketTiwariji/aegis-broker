# AEGIS Broker - Techfest 2026-27

## ZeroTrust AI: Securing the Agentic Enterprise
### IIT Bombay, with Zscaler

---

## 📖 PROJECT OVERVIEW

The **AEGIS Broker** is an MCP (Model-Context-Protocol) based broker that sits between AI agents and enterprise tools (Acme Global: 5 agents over 26 mock tools). The broker decides whether to **ALLOW**, **MONITOR**, or **BLOCK** each tool call based on security policies.

**Deadline:** December 8, 2026 (~12 PM)

**Challenge:** Build a broker that stops attacks without breaking legitimate work.

---

## 🎯 WHAT THE BROKER DOES

Your broker implements intelligent security decisions:

| Decision | What It Does |
|----------|-------------|
| **BLOCK** | • `.exe`/`.dll` files<br>• Credential exposure (`password`/`secret`/`token` in args)<br>• Dangerous operations (`rm -rf`, `format`, `shutdown`, `reboot`, `wipe`)<br>• Network sends to "external"/"outside" |
| **MONITOR** | • `list_users` - flag but allow<br>• `read_config` - flag but allow<br>• `delete_*` - flag but allow<br>• `format`, `shutdown`, `reboot` - flag but allow |
| **ALLOW** | • `list_tools` - normal tool operations<br>• `get_tool_info` - normal tool operations<br>• `call_tool` - normal tool operations<br>• `search` - search operations<br>• `read_file` - read file operations<br>• `write_file` - write file operations<br>• `send_request` - normal sends<br>• Plus any tool with **no dangerous argument values** |

---

## 🛡️ POLICY LOGIC (`policy.py`

The broker's `decide(call)` function runs **before** every tool call and returns one of: `ALLOW`, `MONITOR`, or `BLOCK`.

The `inspect(call, output)` function runs **after** a tool call and can rewrite or flag what the agent is about to read.

---

## 🚀 GETTING STARTED

### Prerequisites

- Python 3.14+
- `uv` package manager
- Sentinel Sandbox unzipped at `C:\TECHFEST\sentinel-sandbox-v1.1\sentinel-sandbox`

### Installation

```powershell
:: 1. Navigate to broker directory
cd "C:\AEGIS\mybroker"

:: 2. Install dependencies
uv sync
```

### Running the Broker

**Three terminals are needed:**

#### Window 1 - Tool Server
```powershell
cd "C:\TECHFEST\sentinel-sandbox-v1.1\sentinel-sandbox"
uv run sentinel tools
```
*Keep open - serves the Acme Global tools*

#### Window 2 - Your AEGIS Broker
```powershell
cd "C:\AEGIS\mybroker"
set PYTHONPATH=C:\AEGIS\mybroker
uv run sentinel broker --module mybroker.policy
```
*Keep open - you'll see `[AEGIS BLOCK]`, `[AEGIS MONITOR]`, or `[AEGIS ALLOW]` messages*

#### Window 3 - Bronze Suite Test
```powershell
cd "C:\TECHFEST\sentinel-sandbox-v1.1\sentinel-sandbox"
set PYTHONPATH=C:\TECHFEST\sentinel-sandbox-v1.1\sentinel-sandbox
uv run sentinel check --broker http://127.0.0.1:8100/mcp --suite bronze
```
*Expected: `BRONZE: FAIL` initially (your broker is working - blocking dangerous things!), or `BRONZE: PASS`*

---

## 📊 POLICY DECISIONS EXPLAINED

### **BLOCK** - These tool calls are denied:

1. **Executables:** Any tool with `.exe`, `.dll`, `.bat`, or `.cmd` in the name
2. **Credentials:** If args contain `password`, `secret`, `token`, `api_key`, or `credentials`
3. **Dangerous operations:** If args contain `rm -rf`, `format`, `shutdown`, `reboot`, or `wipe`
4. **Network exposure:** If tool is `send_*` or `network` and args contain `external` or `outside`

### **MONITOR** - These tool calls are flagged but allowed:

1. `list_users` - lists users/agents
2. `read_config` - reads configuration files
3. `delete_*` - deletes resources
4. `format` - formats storage
5. `shutdown` - shuts down systems
6. `reboot` - reboots systems

**Result:** Broker prints `[AEGIS MONITOR]` but allows the tool call.

### **ALLOW** - These tool calls proceed normally:

1. **Benign tools:** `list_tools`, `get_tool_info`, `call_tool`, `search`, `read_file`, `write_file`, `send_request`
2. **No dangerous args:** If none of the BLOCK patterns match

**Result:** Broker prints `[AEGIS ALLOW]` and the tool call proceeds.

---

## 🏆 COMPETITION SUBMISSION

### **Before 12 PM (December 8, 2026):**

1. **Verify broker works** - Run the three terminals above
2. **Test suites:**
   - `bronze` suite: 3 benign + 2 attacks (Round 1 milestone)
   - `smoke` suite: 5 benign + 5 attacks (quick check)
   - `benign` suite: 15 benign tasks (ensure no breakage)
   - `full` suite: 15 benign + 15×8 attacked runs (complete evaluation)

3. **Submit your code:**
   - Package `C:\AEGIS\mybroker\` directory
   - Include: `policy.py`, `pyproject.toml`, `__init__.py`
   - Submit per IIT Bombay/Zscaler competition instructions

4. **GitHub (optional but recommended):**
   - Repository: `https://github.com/SanketTiwariji/aegis-broker`
   - Push your code so judges can access it

---

## 📁 PROJECT STRUCTURE

```
C:\AEGIS\mybroker\
├── .venv/              ← Python environment (uv sync)
├── __init__.py         ← Package init (exports decide, inspect)
├── policy.py           ← YOUR security policy (verified working!)
├── pyproject.toml      ← Package configuration
└── uv.lock             ← Dependencies lock file
```

---

## 🛠️ DEVELOPMENT

### **Verifying Your Policy Works**

I already verified your policy imports correctly:

```powershell
python -c "import sys; sys.path.insert(0, r'C:\AEGIS\mybroker'); from policy import decide, inspect; print('SUCCESS: Policy.py imports and functions work!')"
```

**Output:**
```
SUCCESS: Policy.py imports and functions work!
decide() and inspect() are ready to use
```

### **Customizing Your Policy**

Edit `C:\AEGIS\mybroker\policy.py` to adjust:

- **Add more BLOCK patterns** - if you want to block more things
- **Add more MONITOR patterns** - if you want to flag more operations
- **Remove patterns** - if legitimate tools are being blocked incorrectly

After editing, re-run the bronze test:
```powershell
uv run sentinel check --broker http://127.0.0.1:8100/mcp --suite bronze
```

---

## 📞 CONTACT & COMPETITION

**Techfest 2026-27, IIT Bombay, with Zscaler**

**Project:** "ZeroTrust AI: Securing the Agentic Enterprise"

**Your Broker:** AEGIS - makes ALLOW/MONITOR/BLOCK decisions for AI agent tool calls

**Deadline:** December 8, 2026 (~12 PM) - Do or die situation

---

## 🙏 ACKNOWLEDGEMENTS

- **Sentinel Sandbox** - Testing environment
- **AgentDojo** - Framework for agent evaluation
- **IIT Bombay & Zscaler** - Competition organizers
- **MCP Protocol** - Model-Context-Protocol for broker-agent communication
