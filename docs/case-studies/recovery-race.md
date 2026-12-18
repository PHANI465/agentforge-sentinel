# The cleanup that forgot a running process

A case study from Sentinel's document worker, November 2026.

## The problem

Sentinel reads documents in a separate process, because a bad file can hang or crash a parser.
Before starting one, it writes a small recovery record with the process id. If Sentinel itself
crashes, the next start reads that record, stops whatever is left and deletes the record.

One rule matters most: **never delete the record while something may still be running.** Once it's
gone, nothing knows that process exists.

Independent review of the first version found that cleanup broke this rule on Linux. A parser
could start a child process and exit. Cleanup saw that the parser was gone, reported
`recovered` and deleted the record, while the child kept running.

## Three versions that failed review

| Version | What it checked | What went wrong |
| --- | --- | --- |
| [1: `cecccad`](../reviews/DOC01-cecccad.md) | Is the recorded process gone? | Its child was still running in the same process group. |
| [2: `69b51fe`](../reviews/DOC01-69b51fe.md) | Is every process in the group gone, according to `/proc`? | If Linux refused to let it read a process entry, the code treated that process as gone. |
| [3: `7ec46ae`](../reviews/DOC01-7ec46ae.md) | The same, but an unreadable entry means "unknown, keep the record" | A process could start a child *after* the list was read, then exit. The child was never on the list. |

In each case the reviewer proved the failure with real Linux processes, adding one simulated
permission error for version 2. The existing tests had missed all three.

## Root cause

The first two bugs were missing cases. The third showed that the method itself was wrong.

Reading `/proc` gives a list of processes at one moment, and then the code checks them one by
one. The system keeps changing in between:

1. Cleanup lists the processes and sees process B.
2. B starts process C, then exits.
3. Cleanup checks B and finds it gone. C isn't on the list.
4. Cleanup decides the group is empty. C is still running.

A list read in advance can show that something is running. It can't prove that nothing is.

## The fix

After the scan, [version 4](../reviews/DOC01-8f7bd87.md) asks the kernel directly whether the
group still exists, using `killpg(group, 0)`. Signal 0 only asks the question. It doesn't stop
anything.

| Kernel's answer | Meaning | Action |
| --- | --- | --- |
| No such group | Nothing is left | Delete the record |
| Yes, or permission denied | Something exists | Keep the record |
| Any other error | Unknown | Keep the record |

Cleanup never signals a group it can't prove it owns, because Linux can reuse an old id for an
unrelated program. The code is in
[supervisor.py](../../tools/document_worker/src/docworker/supervisor.py), in `_group_exists`.

## Testing a race without luck

Adding delays and hoping for the right timing gives a test that sometimes passes by accident.
[This test](../../tools/document_worker/tests/test_review_r58_race.py) forces the exact order:

1. A real process waits on a pipe.
2. The test lets cleanup read the real process list, then pauses it.
3. It releases the process, which starts a child, reports the child's id and exits.
4. Cleanup continues with its outdated list.

The test then checks that the record is kept, no signal was sent and the child is still alive.
After the child is stopped, it checks that cleanup finishes normally. The order comes from
blocking pipes, not from sleep timing.

In the final review, all 195 worker tests passed on Ubuntu. The reviewer's own version of the
failing case also kept the record.

## What remains

- **Cleanup can be too cautious.** A finished process that hasn't been fully cleared by its
  parent still counts, so the record stays until a later attempt. That is deliberate.
- **A process could leave the group.** A child that starts its own session would not be found by
  a group check. This follows from how Linux process groups work. The reviews did not test it.
- **It isn't a sandbox.** The worker is limited to public and synthetic files on one computer.
- **A related Windows problem was separate.** The same review found that replacing a recovery
  file could fail if another process had it open. It has its own fix
  and [tests](../../tools/document_worker/tests/test_record_replace_race.py).

## What I took from it

- "I didn't find it" and "it isn't there" are different answers. Code that deletes things needs
  the second one.
- When a check fails twice, question the method before adding another case.
- Ask the component that knows the truth. Here, that was the kernel.
- Reviews that run real processes find bugs that the author's own tests miss.

This project was built with AI coding assistants. One wrote the worker and another reviewed it
independently, under the owner's direction. The linked reviews show every rejected version.
