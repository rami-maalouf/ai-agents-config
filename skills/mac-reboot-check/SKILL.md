---
name: mac-reboot-check
description: Verify recovery of a remotely used Mac after a planned restart, including disk unlock, GUI login, and an actual application task.
---

# Verify a remote Mac after restart

Record the target computer name, macOS version, boot time (`sysctl -n kern.boottime`), and the service the user needs. Verify current connectivity and identify how the user can reach the Mac if its normal remote-access app has not started. For an encrypted Mac, distinguish reaching the preboot unlock screen from reaching a running operating system. Establish a recovery route and a suitable maintenance window before restarting.

After the planned restart, reconnect and compare boot times. Record when SSH works, which user owns the console (`stat -f %Su /dev/console`), and whether someone had to log in through Screen Sharing. Confirm the intended application is running. From the original client, perform one harmless operation through its normal interface, such as asking a remote development session to report the host name. Record the result and the remaining manual steps.

If testing offsite recovery, connect from outside the target LAN. Keep the outcome of a warm restart separate from power-loss recovery. A reachable host or running process alone cannot establish that the application resumed its work.
