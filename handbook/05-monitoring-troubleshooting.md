# 05 - Monitoring and Troubleshooting

## The troubleshooting order that saves time

1. Read the exact command error from the first meaningful line, not only the final stack trace.
2. Run `jps` and verify expected daemons.
3. Check the relevant web UI.
4. Check component logs under `$HADOOP_HOME/logs` or `HADOOP_LOG_DIR`.
5. Verify effective configuration with `hdfs getconf`, `yarn getconf`, or `hadoop getconf`.
6. Test the smallest boundary: Java, SSH, HDFS, YARN, then the application.

Change one cause at a time and restart only the affected service when possible. Random multi-file edits destroy evidence.

## Know where logs live

Daemon logs explain cluster-service failures. YARN application logs explain mapper, reducer, and container failures.

```bash
printf 'HADOOP_LOG_DIR=%s\n' "${HADOOP_LOG_DIR:-$HADOOP_HOME/logs}"
ls -lh "${HADOOP_LOG_DIR:-$HADOOP_HOME/logs}"
tail -n 100 "$HADOOP_HOME"/logs/*namenode*.log
tail -n 100 "$HADOOP_HOME"/logs/*datanode*.log
tail -n 100 "$HADOOP_HOME"/logs/*resourcemanager*.log
tail -n 100 "$HADOOP_HOME"/logs/*nodemanager*.log
```

For application task logs, use:

```bash
yarn logs -applicationId <id>
```

## Common failure: `JAVA_HOME` is wrong

| Symptom                        | Likely cause                                | Fix                                                         |
| ------------------------------ | ------------------------------------------- | ----------------------------------------------------------- |
| `JAVA_HOME` is not set         | Daemon scripts cannot locate Java           | Set `JAVA_HOME` in both `~/.bashrc` and `hadoop-env.sh`.    |
| `UnsupportedClassVersionError` | Compile and runtime Java versions differ    | Use JDK 17 consistently; clean and rebuild classes.         |
| `java` works but daemon fails  | Non-interactive SSH shell lacks environment | Set `JAVA_HOME` in `hadoop-env.sh` and export Hadoop paths. |

## Common failure: SSH or pdsh

```bash
ssh localhost 'hostname; whoami; java -version'
grep -n PDSH_RCMD_TYPE ~/.bashrc
export PDSH_RCMD_TYPE=ssh
sudo systemctl status ssh
```

If the start script reports rsh or socket permission errors, pdsh may be using rsh. If `Permission denied (publickey)` appears, repair `~/.ssh` permissions and `authorized_keys`.

## Common failure: NameNode runs but DataNode does not

A common learning-cluster cause is an incompatible cluster ID after the NameNode was reformatted while the DataNode directory still contains data from the previous namespace. Confirm this in the DataNode log.

### Destructive learning-only reset

Use this only for a disposable lab. It destroys HDFS data in the configured directories.

```bash
stop-yarn.sh
stop-dfs.sh
# LEARNING CLUSTER ONLY - destroys all HDFS data in these directories
rm -rf ~/hadoop_data/hdfs/namenode/*
rm -rf ~/hadoop_data/hdfs/datanode/*
hdfs namenode -format
start-dfs.sh
start-yarn.sh
```

## Common failure: connection refused

```bash
jps
ss -ltnp | grep -E '(:9000|:9870|:8088|:8042|:19888)'
hdfs dfsadmin -report
yarn node -list -all
```

Connection refused usually means the daemon is not listening, the hostname or port is wrong, or a firewall/network namespace blocks access. Check the process and its log before changing application code.

## Common failure: output directory already exists

MapReduce refuses to overwrite an existing output directory because accidental overwrites are dangerous.

```bash
hdfs dfs -rm -r -f /user/$USER/labs/job/output
# Then submit the job again
```

In production, use unique partitioned output paths or atomically rename a completed staging directory instead of deleting blindly.

## Common failure: job remains ACCEPTED

Check these possibilities:

- No NodeManager is registered.
- Requested container memory exceeds the YARN maximum allocation.
- Available memory is below the scheduler minimum allocation.
- The queue has no capacity or the cluster is fully used.
- NodeManager health checks mark the node unhealthy, often because of disk space.

```bash
yarn application -list -appStates ACCEPTED
# Then inspect a specific application
yarn application -status application_XXXXXXXXXXXX_0001
# Resource settings
yarn getconf -confKey yarn.nodemanager.resource.memory-mb
yarn getconf -confKey yarn.scheduler.minimum-allocation-mb
yarn getconf -confKey yarn.scheduler.maximum-allocation-mb
```

## Common failure: container killed for memory

First inspect logs to determine whether the program has a memory leak, reads whole files into memory, or needs a larger container.

```bash
yarn logs -applicationId application_XXXXXXXXXXXX_0001 | less
# Per-job examples - adjust carefully
-D mapreduce.map.memory.mb=1024
-D mapreduce.map.java.opts=-Xmx768m
-D mapreduce.reduce.memory.mb=2048
-D mapreduce.reduce.java.opts=-Xmx1536m
```

Keep Java heap lower than container memory for JVM overhead, native memory, and the Streaming child process.

## Common failure: permission denied in HDFS

```bash
hdfs dfs -ls -d /path /path/to /path/to/target
hdfs dfs -getfacl /path/to/target
whoami
# Example correction by the owner or HDFS administrator
hdfs dfs -chown -R $USER:$USER /user/$USER
hdfs dfs -chmod 750 /user/$USER
```

Directory execute permission is required to traverse a path. A readable file can still be inaccessible when a parent directory blocks traversal.

## Native library warning

`Unable to load native-hadoop library` can be a warning rather than a fatal error. Hadoop may fall back to Java classes.

```bash
hadoop checknative -a
```

## Disk-space and temp-directory problems

YARN and MapReduce use local disk for localized files, spills, shuffle, and logs. Free HDFS space and free local disk are separate resources.

```bash
df -h
du -sh ~/hadoop_data ~/hadoop_tmp "$HADOOP_HOME/logs" 2>/dev/null
hdfs dfs -df -h /
hdfs dfs -du -h -s /user/$USER
```

## Reproducible health check

Save this as `health-check.sh` and run it whenever you need a compact cluster snapshot.

```bash
#!/usr/bin/env bash
set -u
echo '=== Versions ==='
java -version 2>&1 | head -1
hadoop version | head -1
echo '=== Java processes ==='
jps
echo '=== HDFS ==='
hdfs dfsadmin -report | sed -n '1,35p'
echo '=== YARN nodes ==='
yarn node -list -all
echo '=== Web ports ==='
ss -ltn | grep -E '(:9870|:8088|:8042|:19888)' || true
echo '=== Disk ==='
df -h / "$HOME"
```

## Checkpoint 5

- Which logs explain a daemon failure versus a mapper failure?
- What is the first command to run when a web UI is unreachable?
- Why can reformatting only the NameNode cause a cluster-ID mismatch?
- Why should Java heap be smaller than YARN container memory?
- What is the difference between local disk free space and HDFS free space?
