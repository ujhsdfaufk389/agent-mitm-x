# Cybersecurity Tools: Authorized Lab Usage Guide

## Prepared for

**Name:** Sanaullah Zafar  
**Registration No.:** CSEC241102055  
**Repository:** https://github.com/ujhsdfaufk389/agent-mitm-x

## Important scope

Use these tools only on systems, binaries, applications, and networks that you own or are explicitly authorized to test. The examples below use `127.0.0.1`, a local virtual machine, or a deliberately vulnerable training lab. Do not scan public IPs, bypass authentication, dump credentials, or debug software without permission.

## 1. Recommended lab workflow

```text
Scope and authorization → Reconnaissance → Web assessment →
Vulnerability validation → Static analysis → Dynamic analysis →
Evidence collection → Report and remediation
```

Create an evidence folder before starting:

```bash
mkdir -p evidence/{nmap,nessus,nikto,burp,ghidra,ida,ollydbg,procmon}
```

Record the date, target, authorization, tool version, command/options, finding, screenshot, and remediation for every test.

## 2. Nmap — network discovery and service identification

### Purpose

Nmap identifies hosts, open ports, service versions, and—when authorized—operating-system clues.

### Safe local example

```bash
nmap -sV -Pn -p 8765 127.0.0.1 -oN evidence/nmap/local-service.txt
```

### Marked options

| Option | Meaning |
|---|---|
| `-sV` | Probe open ports for service/version information |
| `-Pn` | Treat the host as online; useful when ping is blocked |
| `-p 8765` | Test only the specified port |
| `127.0.0.1` | Local lab target |
| `-oN` | Save readable output to a file |

### A-to-Z procedure

1. Confirm the target is in scope.
2. Start with one host and a small approved port list.
3. Run the command and read the `STATE`, `SERVICE`, and `VERSION` columns.
4. Repeat only for approved ports or the approved lab subnet.
5. Save output with `-oN`, then verify findings using the actual service owner.
6. Do not treat a version banner alone as proof of a vulnerability.

## 3. Nessus — vulnerability assessment

### Purpose

Nessus performs authenticated or unauthenticated vulnerability checks using plugins and produces severity-based findings.

### GUI procedure

1. Start the Nessus service and open its local HTTPS interface.
2. Select **New Scan**.
3. Select **Basic Network Scan** for a first lab assessment.
4. Enter only an authorized lab target, such as a VM address.
5. Set a clear scan name and keep the default safe discovery settings.
6. Save, then select **Launch**.
7. Open the completed scan and review **Hosts**, **Vulnerabilities**, and **Remediations**.
8. Export a PDF/HTML/CSV report only after reviewing false positives and affected assets.

### Marked options

| Screen/option | What to check |
|---|---|
| Scan template | Basic Network Scan for a controlled first run |
| Targets | Authorized lab IP/FQDN only |
| Credentials | Use a dedicated lab account; never paste production passwords into a report |
| Policies/plugins | Record the plugin/feed date and scan policy |
| Results | Check severity, evidence, affected host, and remediation |

## 4. Nikto — web server hygiene checks

### Purpose

Nikto checks a web server for common dangerous files, insecure headers, outdated components, and configuration issues. It can be noisy and should be limited to authorized web servers.

### Safe local example

```bash
nikto -h http://127.0.0.1:8765 -output evidence/nikto/local-web.txt
```

### Marked options

| Option | Meaning |
|---|---|
| `-h` | Approved HTTP/HTTPS target |
| `-output` | Save findings to an evidence file |
| `-ssl` | Use when the approved target is HTTPS |

### Procedure

Confirm the local application is running, execute the scan, group results by server/header/file, verify each result manually, and report only reproducible issues. Do not use Nikto against third-party websites.

## 5. Burp Suite — web request inspection

### Purpose

Burp Suite is an intercepting proxy for observing and testing web requests in an authorized application.

### Lab setup

1. Open Burp Suite and create a temporary project.
2. Use **Proxy → Proxy settings** and confirm the local listener, normally `127.0.0.1:8080`.
3. Configure a separate lab browser to use that proxy.
4. Add only the lab application to **Target → Scope**.
5. Browse the lab application and review **Proxy → HTTP history**.
6. Send one approved request to **Repeater** for controlled, non-destructive verification.
7. Record the request, response, status code, evidence, and recommended fix.

### Marked options

| Burp area | Use |
|---|---|
| Proxy listener | Local browser-to-Burp connection |
| Intercept | Pause a request for inspection; turn it off when not needed |
| HTTP history | Evidence of requests and responses |
| Target scope | Prevent accidental work outside the lab |
| Repeater | Manually repeat a request in a controlled test |
| Logger/Export | Preserve evidence with sensitive values redacted |

Never test login bypass, destructive actions, or real accounts without written authorization.

## 6. Ghidra — static reverse engineering

### Purpose

Ghidra analyzes executable files without running them. It provides disassembly, decompilation, strings, symbols, cross-references, and a graph view.

### Procedure

1. Open Ghidra and create a **Non-Shared Project**.
2. Import a permitted sample binary using **File → Import**.
3. Accept the detected format and processor language.
4. Open the program in **CodeBrowser**.
5. Accept **Auto Analysis** for a first pass.
6. Review **Symbol Tree**, **Functions**, **Defined Strings**, and **Decompiler**.
7. Select a function and use **References → Show References To**.
8. Rename functions/variables only when supported by evidence.
9. Save the project and export notes/screenshots; do not modify the original sample.

### Marked options

| Ghidra view | Purpose |
|---|---|
| CodeBrowser | Main analysis workspace |
| Listing | Assembly instructions and addresses |
| Decompiler | C-like interpretation of a function |
| Symbol Tree | Functions, labels, namespaces, and imports |
| Strings | Human-readable strings that guide triage |
| Function Graph | Control-flow relationships |

## 7. IDA Pro — static analysis and disassembly

### Purpose

IDA Pro creates an interactive disassembly database and supports graph-based analysis. The Hex-Rays decompiler is a separate licensed component.

### Procedure

1. Open IDA and select a permitted executable.
2. Confirm the processor type and file format.
3. Allow initial auto-analysis to complete.
4. Review **Functions**, **Strings**, **Imports**, and **Exports**.
5. Use **Jump → Jump to function** or the Functions window to navigate.
6. Use **X** or the references command to inspect callers/callees.
7. Use **Graph View** to understand branches and control flow.
8. Add comments and evidence-based names, then save the IDB/database.

### Marked options

| IDA area | Purpose |
|---|---|
| IDA View | Disassembly listing |
| Functions window | Function inventory |
| Strings window | Triage clues |
| Imports/Exports | External API boundaries |
| Graph View | Control-flow visualization |
| Hex-Rays decompiler | Optional C-like view; license may be required |

## 8. OllyDbg — Windows x86 dynamic debugging

### Purpose

OllyDbg is a Windows x86 debugger for observing a permitted test program while it runs.

### Procedure

1. Use a disposable Windows VM and a benign training executable.
2. Open the executable in OllyDbg.
3. Press **F9** to run until a breakpoint or exit.
4. Use **F7** to step into and **F8** to step over instructions.
5. Set a breakpoint only at an approved function or address.
6. Observe registers, stack, memory, and the CPU/disassembly view.
7. Use **Shift+F9** only when handling an approved exception during debugging.
8. Record the address, instruction, register state, and reason for the breakpoint.

### Marked options

| Key/window | Purpose |
|---|---|
| `F9` | Run/continue |
| `F7` | Step into |
| `F8` | Step over |
| Breakpoint | Pause at a selected instruction |
| CPU window | Assembly, registers, flags, and stack |
| Memory dump | Inspect process memory; do not alter third-party software |

OllyDbg is primarily for 32-bit x86 programs; use an appropriate modern debugger for x64 samples.

## 9. Process Monitor — Windows system activity

### Purpose

Process Monitor (Procmon) records real-time file-system, Registry, process, and thread activity.

### Procedure

1. Run Procmon as Administrator in a disposable Windows VM when required.
2. Accept the license prompt if shown.
3. Press **Ctrl+E** to stop capture before configuring filters.
4. Open **Filter → Filter...**.
5. Add `Process Name is example.exe Include` for the approved sample.
6. Add an operation filter such as `Operation is CreateFile Include` when needed.
7. Press **Ctrl+E** to start capture.
8. Reproduce the approved action once.
9. Stop capture with **Ctrl+E**, review events, and save a `.PML` evidence file.

### Marked options

| Option | Purpose |
|---|---|
| `Ctrl+E` | Start/stop event capture |
| Filter | Reduce noise without deleting the original source |
| Process Name | Focus on one approved process |
| Operation | Focus on file, Registry, or process activity |
| Process Tree | Understand parent/child process relationships |
| Save | Preserve `.PML` evidence for review |

## 10. Evidence and reporting template

For every result, record:

```text
Finding ID:
Tool and version:
Date/time:
Authorized target:
Command or GUI options:
Observed evidence:
Screenshot filename:
Risk/severity:
Reproduction boundary:
Recommended remediation:
Validation after remediation:
```

## 11. Real interface screenshots

The following screenshots were downloaded from public vendor/documentation pages. They are included as authentic interface references; the version and sample target shown in an image may differ from the local lab. The marked options in the text above are the recommended safe settings for the presentation demo.

### Nmap / Zenmap

![Real Zenmap interface](../screenshots/internet/01-zenmap.png)

Source: Nmap screenshot archive — https://nmap.org/5/screenshots/zenmap-5-nmapout-885x793.png

### Burp Suite HTTP history

![Real Burp Suite HTTP history](../screenshots/internet/02-burp-http-history.png)

Source: PortSwigger documentation — https://portswigger.net/burp/documentation/desktop/getting-started/reissuing-http-requests

### OllyDbg CPU/debugger layout

![Real OllyDbg interface](../screenshots/internet/03-ollydbg.png)

Source: OllyDbg official site — https://ollydbg.de/version2.html

### Process Monitor

![Real Process Monitor interface](../screenshots/internet/04-procmon.png)

Source: Microsoft Sysinternals — https://learn.microsoft.com/en-us/sysinternals/downloads/procmon

### Nikto output example

![Real Nikto output](../screenshots/internet/05-nikto.png)

Source: Infosec Institute lab walkthrough — https://www.infosecinstitute.com/resources/capture-the-flag/lampiao-1-ctf-walkthrough/

### Ghidra CodeBrowser

![Real Ghidra CodeBrowser](../screenshots/internet/06-ghidra-14.png)

Source: U.S. Army Research Laboratory technical report, Fig. 6 — https://arl.devcom.army.mil/wp-content/uploads/sites/3/ARL-TR-9129.pdf

### IDA Pro interface

![Real IDA Pro interface](../screenshots/internet/07-ida-01.png)

Source: Hex-Rays customization tutorial — https://hex-rays.com/hubfs/freefile/customize.pdf

## 12. Real screenshot sources

The following are authentic vendor documentation pages for interface references. Use screenshots captured from the installed tool or these official pages; do not fabricate tool screens:

- Nmap reference: https://nmap.org/book/man.html
- Tenable Nessus scan results: https://docs.tenable.com/nessus/Content/ScanResults.htm
- Ghidra documentation: https://ghidra.re/ghidra_docs/
- Hex-Rays IDA graph mode: https://hex-rays.com/blog/ida-graph-mode
- OllyDbg quick start: https://www.ollydbg.de/quickst.htm
- PortSwigger Burp documentation: https://portswigger.net/burp/documentation
- Microsoft Process Monitor: https://learn.microsoft.com/en-us/sysinternals/downloads/procmon

