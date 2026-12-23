<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/NikhilGogu/NikhilGogu/live/hero-dark.svg">
  <img src="https://raw.githubusercontent.com/NikhilGogu/NikhilGogu/live/hero-light.svg" width="100%" alt="Nikhil Reddy Gogu, PhD student in Finance at the ICMA Centre, University of Reading. A year of GitHub contributions drawn as a skyline.">
</picture>
</p>

[nikhil.chat](https://www.nikhil.chat) · [LinkedIn](https://www.linkedin.com/in/nikhilgogu/) · [ORCID](https://orcid.org/0009-0006-5331-1082) · [Kaggle](https://www.kaggle.com/nikhilreddygogu) · [X](https://x.com/nikhildotchat)

## Question answering

### [IEEE Computational Intelligence Society Challenge 2026](https://cis.taskforce.ieee.org/gpais/tc-domain-qa-llms/)

Finalist with a solo entry, second of 125 in Phase 1. The system finds the right passages in long technical reports, and a language model answers from them.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/ieee-dark.svg">
  <img src="assets/ieee-light.svg" width="100%" alt="The system searches long technical reports, keeps the passages that matter, and a language model answers from them. A solo entry, it came second of 125 in Phase 1.">
</picture>
</p>

The challenge puts expert questions from two specialist fields to a language model: a particle accelerator facility under construction in Granada, Spain, and AI research papers. The entry reads the source PDFs on the organisers' server, with no internet access and a fixed time limit.

## Real-time systems

Three entries in the QNX Global Hackathon 2026, built on QNX OS 8.0 with [Yashaswin Puranik](https://github.com/puranikyashaswin).

### [QNX Trace Studio](https://github.com/NikhilGogu/qnx-trace-studio)

Reads a QNX 8.0 kernel trace and tells you why a request was late: the server it waited on, a mutex owner, or the thread that held the CPU. In CI, it fails the build and gives the reason.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/trace-studio-dark.svg">
  <img src="assets/trace-studio-light.svg" width="100%" alt="Three thread lanes from a QNX kernel trace. hi, at priority 30, waits in SEND past its deadline. Its server psrv-rx, at priority 10, is READY. hog, at priority 20, holds CPU 0, the only CPU the server may use. Trace Studio reports a suspected priority inversion.">
</picture>
</p>

We planted 10 kinds of scheduling bug and captured each three times on each of two machines. Trace Studio named the planted cause in 58 of the 60 captures. A deadline-only check flagged all 60 and named no cause.

[Demo video](https://youtu.be/cZxtqdYUI-M) · [Codelab](https://nikhil-qnx-codelabs.pages.dev/find-priority-inversion/) · [Devpost](https://devpost.com/software/qnx-trace-studio)

### [CAN FD for QNX in QEMU](https://github.com/NikhilGogu/qnx-ctucanfd)

A native QNX 8.0 driver for the CAN FD controller QEMU emulates, built on the CAN DDK, so CAN FD software for QNX runs and is tested on a Linux workstation. If the driver stops, a supervisor starts a new one, and the programs above it reopen their devices and carry on.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/can-fd-dark.svg">
  <img src="assets/can-fd-light.svg" width="100%" alt="On QNX OS 8.0 in QEMU, the program ecu-sim sends CAN FD frames through the driver dev-can-ctucanfd and the emulated controller ctucan_pci to vcan0 on the Linux host, where candump prints them. When the driver stops, ctucan-supervisor starts a new one and ecu-sim reopens its devices.">
</picture>
</p>

A fix from this work is merged in QEMU master: QEMU's model of the controller never sent a ready buffer with priority 0 ([commit d639f909](https://github.com/qemu/qemu/commit/d639f909a00ef9ca1fd367854149158e46fdad22), written by Yashaswin). A developer outside the team ran the driver in an aarch64 virtual machine ([pull request #18](https://github.com/NikhilGogu/qnx-ctucanfd/pull/18)).

[Demo video](https://youtu.be/bKXuAaBm30w) · [Codelab](https://nikhil-qnx-codelabs.pages.dev/qnx-canfd-qemu/) · [Devpost](https://devpost.com/software/can-fd-for-qnx-in-qemu)

### [qnx-mcp](https://github.com/NikhilGogu/qnx-mcp)

Lets an AI coding agent build, run and debug programs on QNX 8.0 through 21 typed tools.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/qnx-mcp-dark.svg">
  <img src="assets/qnx-mcp-light.svg" width="100%" alt="In 50 runs of a program that hangs, plain SSH left 50 processes running and qnx-mcp left none. Given 40 stale core files, gdb printed 30 unreadable stacks and 10 with the wrong function names, and qnx-mcp refused all 40.">
</picture>
</p>

In 50 stuck test runs, plain SSH left all 50 programs running; qnx-mcp left none. Given 40 cases where the core file on the target did not belong to the run being debugged, `gdb` warned that the core might not match and printed a stack anyway, and none of the 40 stacks was right. qnx-mcp refused all 40 and said why.

[Demo video](https://youtu.be/rCrVUkZvt9k) · [Codelab](https://nikhil-qnx-codelabs.pages.dev/qnx-mcp-agent-target/) · [Devpost](https://devpost.com/software/qnx-mcp-give-your-ai-coding-agent-a-qnx-target)

## Machine learning

### [Measure first](https://github.com/NikhilGogu/measure-first)

Code, task lists and paper for "Measure first: local scoring and training for small Gemma 4 coding agents" (Gemma 4 Developer Agent Competition, paper track). A task counts only when it passes two controls: the reference patch must pass and an empty patch must fail.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/measure-first-dark.svg">
  <img src="assets/measure-first-light.svg" width="100%" alt="Of the competition's 129 public tasks, 50 pass both controls. On those 50 tasks, Gemma 4 E4B resolved 3 with the starter agent and 7 with cx. The release also lists 86 evaluation tasks, one per repository, and 3,046 training tasks from other repositories.">
</picture>
</p>

The release lists 86 SWE-rebench evaluation tasks, one per repository, and 3,046 training tasks that share no repository with them. It includes cx, a tool that finds, shows and replaces code by reference with a compile check, and a LoRA trainer for the QAT checkpoints.

[Paper](https://github.com/NikhilGogu/measure-first/blob/main/paper/paper.pdf)

### [Ferrotensor](https://github.com/puranikyashaswin/ferrotensor)

A pure-Rust GPU ML framework by Yashaswin Puranik: tensors, autograd and LoRA fine-tuning on Metal, Vulkan and DX12 through wgpu and hand-written WGSL kernels. My merged pull requests export Qwen2 checkpoints, SentencePiece tokenizers and LoRA adapters to GGUF, compute class-id `nll_loss` on the GPU, and skip the stores of dead intermediates in fused chains.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/NikhilGogu/NikhilGogu/live/ferrotensor-dark.svg">
  <img src="https://raw.githubusercontent.com/NikhilGogu/NikhilGogu/live/ferrotensor-light.svg" width="100%" alt="My pull requests most recently merged into Ferrotensor.">
</picture>
</p>

[Merged pull requests](https://github.com/puranikyashaswin/ferrotensor/pulls?q=is%3Apr+author%3ANikhilGogu+is%3Amerged) · [ferrotensor.dev](https://ferrotensor.dev)
