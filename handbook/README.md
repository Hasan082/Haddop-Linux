# Hadoop 3.5.0 - The 80/20 Practical Handbook

A hands-on path from a single-node Ubuntu setup to confident HDFS, YARN, and MapReduce use.

## 80/20 focus

Master these ideas before exploring the wider ecosystem:

- The Hadoop mental model.
- HDFS files, blocks, replication, and the shell.
- YARN application execution.
- MapReduce shuffle mechanics.
- Logs, counters, and web UIs.
- The small-files problem.
- Repeated practice and failure recovery.

## Chapters

| Chapter                                                                           | Practice focus                                                                   |
| --------------------------------------------------------------------------------- | -------------------------------------------------------------------------------- |
| [01 - Core mental model](01-core-mental-model.md)                                 | Hadoop layers, modes, daemons, Java 17, and environment verification.            |
| [02 - HDFS](02-hdfs.md)                                                           | HDFS architecture, paths, blocks, permissions, commands, and administration.     |
| [03 - YARN and MapReduce](03-yarn-mapreduce.md)                                   | Containers, application flow, resource sizing, shuffle, splits, and counters.    |
| [04 - Jobs](04-jobs.md)                                                           | Built-in examples, Java WordCount, Python Streaming, sales totals, and web logs. |
| [05 - Monitoring and troubleshooting](05-monitoring-troubleshooting.md)           | Logs, common failures, health checks, and recovery habits.                       |
| [06 - Performance, security, and ecosystem](06-performance-security-ecosystem.md) | Tuning order, compression, skew, security, multi-node thinking, and tools.       |
| [07 - Projects and roadmap](07-projects-roadmap.md)                               | Portfolio project, experiments, interview questions, 30-day plan, and rubric.    |
| [Appendix](appendix.md)                                                           | Daily commands, XML templates, checkpoint answers, and official references.      |

## How to use these files

1. Read one section.
2. Run its commands immediately.
3. Record command, expected result, actual result, and explanation.
4. Break the cluster intentionally after a lab, then repair it.
5. Explain architecture diagrams aloud in your own words.

> [!NOTE]
> This handbook assumes pseudo-distributed mode: real Hadoop daemons running as separate processes on one machine.
