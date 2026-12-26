# Hadoop 3.5.0 Practice Workspace

A Markdown learning path built from the two supplied PDFs:

- [Install Hadoop on Ubuntu](installation.md) - the complete command-by-command setup guide.
- [80/20 Practical Handbook](handbook/README.md) - the handbook split into focused practice chapters.

## Recommended order

1. Complete [the installation guide](installation.md).
2. Read [the core mental model](handbook/01-core-mental-model.md).
3. Work through [HDFS](handbook/02-hdfs.md) and [YARN and MapReduce](handbook/03-yarn-mapreduce.md).
4. Run the [Java and Python jobs](handbook/04-jobs.md).
5. Use [monitoring and troubleshooting](handbook/05-monitoring-troubleshooting.md) whenever something fails.
6. Finish with [performance, security, projects, and the roadmap](handbook/06-performance-security-ecosystem.md) and [the project plan](handbook/07-projects-roadmap.md).
7. Keep the [appendix](handbook/appendix.md) open as a command and answer-key reference.

## Target environment

Ubuntu 22.04 or 24.04, Apache Hadoop 3.5.0, and OpenJDK 17. The setup is a single-node, pseudo-distributed learning cluster. Do not expose it to an untrusted network.

## Practice habit

For each command, predict what will change, run it, and record the expected result and the actual result in a lab notebook. The goal is to understand what Hadoop does, not just to make a command succeed.
