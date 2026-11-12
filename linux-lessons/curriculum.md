# Daily Linux lesson curriculum (one per day, ~1 hour read + hands-on lab)
Skip: display stack, memory (already covered).
Status: mark each day [x] with artifact URL and date when published.

1. [x] Shell fundamentals: how bash parses a command line, PATH, pipes, redirection (2026-10-23, https://claude.ai/artifact/LLUPvh8GSUbAEp2gbqak4H)
2. [x] Filesystem hierarchy (FHS) and everything-is-a-file: /proc, /sys, /dev (2026-10-24, https://claude.ai/artifact/L1Mdk6hsdmqtCH5LSwoWe4)
3. [x] Users, groups, permissions, umask, setuid, ACLs, sudo (2026-10-25, https://claude.ai/artifact/JaNCf3gVewQAo2Tto84Sx1)
4. [x] Processes: fork/exec, PIDs, process tree, /proc/<pid>, zombies and orphans (2026-10-26, https://claude.ai/artifact/VSXd16c146zU3PAnxB4PRt)
5. [x] Signals, job control, terminals and sessions (2026-10-27, https://claude.ai/artifact/6tL2NSUcZAaK3UAT1KgdKX)
6. [x] Syscalls and the user/kernel boundary (strace) (2026-10-28, https://claude.ai/artifact/MDirfU3XveNcnGuzf7uxqf)
7. [x] CPU scheduling: CFS/EEVDF, nice, priorities, real-time, affinity (2026-10-29, https://claude.ai/artifact/Lu6ScZHfm6bzib1JFCApKs)
8. [x] Boot process: firmware, GRUB, kernel, initramfs, PID 1 (2026-10-30, https://claude.ai/artifact/KfLtWpC85ykmaLSQud8fR3)
9. [x] systemd: units, targets, journald, timers (2026-10-31, https://claude.ai/artifact/9CHdDZ5WP9zJAvH46aaho2)
10. [x] Storage stack: block devices, partitions, LVM, RAID, I/O schedulers (2026-11-01, https://claude.ai/artifact/E6X52ZoNi9UfHaGW7Xg5U8)
11. [x] Filesystems: VFS, inodes, ext4/xfs/btrfs, journaling, mounts (2026-11-02, https://claude.ai/artifact/CsxysLFGnKPWBXBhSAFRw2)
12. [x] Page cache, buffered vs direct I/O, fsync (I/O path end to end) (2026-11-03, https://claude.ai/artifact/LD62Wa5yWYU7bftHYK5C28)
13. [x] Package management: dpkg/apt, rpm/dnf, shared libraries, ld.so (2026-11-04, https://claude.ai/artifact/C5JbUWp7Wm8n4tffxprgGW)
14. [x] Building software: compilers, ELF, linking, Makefiles (2026-11-05, https://claude.ai/artifact/HVwx7KeatSSs1u3ce8Z5TA)
15. [x] Networking 1: sockets, TCP/IP stack in the kernel, ss, ip (2026-11-06, https://claude.ai/artifact/64dq3bQV6GPsY86G6s6ar8)
16. [x] Networking 2: routing, ARP, DNS resolution, netfilter/nftables (2026-11-07, https://claude.ai/artifact/EgeEMVKqsX8f76eAFnX5ct)
17. [x] Networking 3: SSH, TLS, troubleshooting with tcpdump (2026-11-08, https://claude.ai/artifact/LUdmZPy2KJJaR7VdSYmybT)
18. [x] Kernel modules, device drivers, udev (2026-11-09, https://claude.ai/artifact/1CCaj1vYJJW57emkYq2rPh)
19. [x] Inter-process communication: pipes, shared memory, Unix sockets, D-Bus (2026-11-10, https://claude.ai/artifact/4tWn6gRyuvt2cgvhZHfH8G)
20. [x] Namespaces (2026-11-11, https://claude.ai/artifact/735djuHYwTMZazkCJBQL4M)
21. [x] cgroups v2 (2026-11-12, https://claude.ai/artifact/UryHfSYyg9zJ5GD2pA5R4Q)
22. [ ] Containers from scratch: what Docker/Podman actually do
23. [ ] Security: capabilities, seccomp, SELinux/AppArmor
24. [ ] Logging and observability: journal, dmesg, auditd
25. [ ] Performance tools 1: top, vmstat, iostat, sar, USE method
26. [ ] Performance tools 2: perf, flame graphs
27. [ ] eBPF and bpftrace
28. [ ] Shell scripting like a pro: robust bash, awk, sed
29. [ ] Virtualization: KVM, QEMU, virtio
30. [ ] Capstone: trace one request from keypress to network packet and back
After 30: start an advanced track (kernel source tour, writing a module, io_uring, NUMA, real-time Linux, etc.) and append to this list.
