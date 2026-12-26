# 07 - Projects, Interview Questions, and Roadmap

## Portfolio project: Web Log Analytics on Hadoop

Build one end-to-end project that you can demonstrate in five minutes and explain in twenty.

- Generate or collect 100 MB to 1 GB of synthetic access logs.
- Store raw logs under `/project/logs/raw/date=YYYY-MM-DD/`.
- Run a map-only cleaning stage that validates and normalizes fields.
- Run an aggregation stage for status counts, bytes, top endpoints, and hourly traffic.
- Record malformed-row counters.
- Compare runtime and counters for one large file versus many small files.
- Enable output compression and compare HDFS space.
- Capture NameNode, ResourceManager, and JobHistory UI screenshots.
- Write a README explaining architecture, commands, results, and lessons.

## Experiments that prove understanding

| Experiment       | What to change                              | What to observe                         |
| ---------------- | ------------------------------------------- | --------------------------------------- |
| Small files      | Split one input into hundreds of tiny files | More map tasks and scheduling overhead  |
| Map-only         | Set reducers to zero                        | No shuffle; `part-m` output files       |
| Reducer count    | Run with 1, 2, and 4 reducers               | Task parallelism and output-file count  |
| Combiner         | Enable/disable a safe sum combiner          | Map output and shuffled bytes           |
| Skew             | Create one extremely frequent key           | One reducer becomes the straggler       |
| Compression      | Compress output                             | Reduced storage/network, added CPU      |
| DataNode failure | Stop one worker in a multi-node lab         | Heartbeat loss and replication behavior |

## Interview questions

1. What happens from `hdfs dfs -put` until a block is safely written?
2. Why does the NameNode not store user file data?
3. What is the difference between a heartbeat and a block report?
4. Why is the SecondaryNameNode not a standby NameNode?
5. What is the difference between an HDFS block and an InputSplit?
6. Explain mapper, combiner, partitioner, shuffle, sort, and reducer.
7. Why must a combiner not affect correctness?
8. How do you diagnose a MapReduce job stuck in ACCEPTED?
9. Why do small files hurt HDFS and MapReduce?
10. What is data locality and why does it matter?
11. What is a YARN container?
12. How do you retrieve logs for a failed YARN application?
13. How does replication differ from backup?
14. Why is simple-mode Hadoop insecure on an untrusted network?
15. When would you use a map-only job?

## 30-day learning plan

| Period     | Outcome                                                                                                    |
| ---------- | ---------------------------------------------------------------------------------------------------------- |
| Days 1-3   | Verify Java 17, environment, SSH, and daemons. Draw the architecture from memory.                          |
| Days 4-7   | Complete every HDFS command lab. Practice `stat`, `du`, `count`, permissions, `fsck`, and `dfsadmin`.      |
| Days 8-10  | Run built-in MapReduce examples. Inspect YARN applications, attempts, counters, and logs.                  |
| Days 11-14 | Compile Java WordCount. Modify tokenization, add a custom counter, and run a map-only variant.             |
| Days 15-18 | Build Python Streaming word count and sales aggregation. Test locally before YARN.                         |
| Days 19-21 | Complete the web-log project. Add malformed-row counters and partitioned HDFS paths.                       |
| Days 22-24 | Create small-file, combiner, reducer-count, and skew experiments. Record counters and timing.              |
| Days 25-27 | Practice failures: stop daemons, break SSH, fill a temp directory, create permission errors, then recover. |
| Days 28-29 | Create a three-node VM lab or document the exact plan if hardware is limited.                              |
| Day 30     | Present the project aloud, answer interview questions, and write a one-page lessons summary.               |

## Self-assessment rubric

| Level                | Evidence                                                                                          |
| -------------------- | ------------------------------------------------------------------------------------------------- |
| Beginner             | Can start Hadoop and copy files but depends heavily on copied commands                            |
| Functional           | Understands daemons, uses HDFS fluently, and runs Java/Streaming jobs                             |
| Confident            | Explains shuffle, counters, resource allocation, and common failure diagnosis                     |
| Job-ready foundation | Completes a reproducible project, reasons about performance, and discusses production security/HA |
| Advanced next step   | Operates multi-node clusters and builds Spark/Hive pipelines with monitoring and security         |
