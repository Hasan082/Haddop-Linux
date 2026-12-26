# 01 - The Core Mental Model

## What problem Hadoop solves

A normal file system and program run on one machine. Hadoop distributes storage and computation across machines and treats hardware failure as expected. Its three foundational components are:

- **HDFS:** distributed storage optimized for very large files and high-throughput streaming access.
- **YARN:** cluster resource management that decides which applications receive CPU and memory.
- **MapReduce:** batch processing that maps input records, groups intermediate values by key, and optionally reduces them.

Hadoop is the framework; HDFS is storage; YARN is resource management; MapReduce is one processing engine. Spark, Hive, and other tools can also use Hadoop storage or YARN.

## Local, pseudo-distributed, and fully distributed modes

| Mode               | What runs                                        | Best use                                     | What it does not teach                      |
| ------------------ | ------------------------------------------------ | -------------------------------------------- | ------------------------------------------- |
| Local / standalone | One Java process using the local file system     | Fast debugging and first examples            | Daemon behavior, HDFS, and YARN             |
| Pseudo-distributed | All daemons as separate processes on one machine | Best beginner lab and realistic control flow | Real network and multi-machine failures     |
| Fully distributed  | Daemons across multiple machines                 | Real cluster and multi-node practice         | Nothing, but it adds operational complexity |

## Daemons to recognize

| Daemon            | Layer     | Responsibility                                                  | Typical UI              |
| ----------------- | --------- | --------------------------------------------------------------- | ----------------------- |
| NameNode          | HDFS      | Owns namespace and maps files to blocks and DataNodes           | http://localhost:9870   |
| DataNode          | HDFS      | Stores block files and serves reads/writes                      | Linked from NameNode UI |
| SecondaryNameNode | HDFS      | Creates metadata checkpoints; not an automatic standby NameNode | http://localhost:9868   |
| ResourceManager   | YARN      | Allocates cluster resources among applications                  | http://localhost:8088   |
| NodeManager       | YARN      | Runs and monitors containers on one machine                     | http://localhost:8042   |
| JobHistoryServer  | MapReduce | Shows completed jobs and task history                           | http://localhost:19888  |

## Java 17 verification

Hadoop 3.5.x requires JDK 17 on the server side. Older Java 8 or Java 11 instructions belong to older Hadoop branches.

```bash
java -version
javac -version
readlink -f "$(which java)"
```

Install or verify prerequisites:

```bash
sudo apt update
sudo apt install -y openjdk-17-jdk openssh-server pdsh
sudo systemctl enable --now ssh
# Print a likely JAVA_HOME from the current java binary
dirname "$(dirname "$(readlink -f "$(which java)")")"
```

These commands identify the actual Java binary and make sure the SSH and pdsh tools required by the daemon scripts exist.

## Installation verification

```bash
# Hadoop binary and version
which hadoop
hadoop version

# Important environment variables
printf 'HADOOP_HOME=%s\n' "$HADOOP_HOME"
printf 'JAVA_HOME=%s\n' "$JAVA_HOME"
printf 'HADOOP_CONF_DIR=%s\n' "$HADOOP_CONF_DIR"

# Confirm configuration directory
ls -la "$HADOOP_HOME/etc/hadoop"

# Confirm Hadoop can build a Java classpath
hadoop classpath | tr ':' '\n' | head -20
```

The first line of `hadoop version` should identify Hadoop 3.5.0. If `which hadoop` is empty, fix `PATH`. If Java errors appear, fix `JAVA_HOME` before continuing.

## Clean environment configuration

Add this to `~/.bashrc`, adjusting `HADOOP_HOME` if needed:

```bash
# Java 17
export JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64
# Hadoop - change this path if necessary
export HADOOP_HOME=$HOME/hadoop
export HADOOP_CONF_DIR=$HADOOP_HOME/etc/hadoop
export HADOOP_COMMON_HOME=$HADOOP_HOME
export HADOOP_HDFS_HOME=$HADOOP_HOME
export HADOOP_MAPRED_HOME=$HADOOP_HOME
export HADOOP_YARN_HOME=$HADOOP_HOME
export PATH=$PATH:$HADOOP_HOME/bin:$HADOOP_HOME/sbin
# Ubuntu's pdsh may otherwise try rsh instead of ssh
export PDSH_RCMD_TYPE=ssh
```

Reload the shell:

```bash
source ~/.bashrc
hadoop version
```

Also set `JAVA_HOME` inside Hadoop:

```bash
nano "$HADOOP_HOME/etc/hadoop/hadoop-env.sh"
# Add or update this line:
export JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64
```

## Checkpoint 1

- Explain HDFS, YARN, and MapReduce in one sentence each.
- Why is pseudo-distributed mode more useful than local mode for learning?
- Why is the SecondaryNameNode not a backup NameNode?
- What exact Java version does your Hadoop process use?
