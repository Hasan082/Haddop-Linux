# 06 - Performance, Security, and the Ecosystem

## Performance tuning: the 80/20 order

1. **File layout:** avoid tiny files; partition sensibly; use splittable formats when appropriate.
2. **Data volume:** filter early, project only needed fields, and use compression.
3. **Shuffle volume:** use safe combiners, map-side filtering, and good keys.
4. **Skew:** find hot keys and redesign partitioning or use two-stage aggregation.
5. **Parallelism:** choose a sensible reducer count and enough input splits.
6. **Memory:** size containers after understanding spills and failures.
7. **Advanced settings:** tune buffers, speculative execution, and scheduler policies last.

## Compression

Compression reduces storage and network transfer at a CPU cost. The important question is whether the format is splittable. A single huge gzip text file is generally not splittable for normal input, which can limit map parallelism.

```bash
# Example job-level output compression properties
-D mapreduce.output.fileoutputformat.compress=true
-D mapreduce.output.fileoutputformat.compress.codec=org.apache.hadoop.io.compress.GzipCodec
# Inspect native codec support
hadoop checknative -a
```

Bzip2, SequenceFile, Avro, Parquet, and ORC have different split and processing properties.

## Reducer count

Reducer count controls parallelism and output part-file count. Start from data volume, available containers, target output size, and downstream needs.

- Too few reducers: long tasks, poor parallelism, and large per-reducer state.
- Too many reducers: scheduling overhead, tiny output files, and excessive shuffle connections.
- Zero reducers: useful for pure filtering or row-wise transformation.

Use one reducer for global ordering or one small output file only when that is genuinely required.

## Data skew

Skew occurs when keys are unevenly distributed. One reducer may receive most values while others finish quickly. Diagnose task durations, reducer input records, and shuffle bytes. Solutions include better keys, salting hot keys, pre-aggregation, custom partitioning, or a two-stage job.

## Speculative execution

Speculative execution launches a duplicate attempt for a suspected straggler. It can help with an unusually slow machine but wastes resources and is unsafe for non-idempotent external side effects.

## NameNode memory and small files

The NameNode keeps namespace and block metadata in memory. More files and blocks mean more metadata objects. Adding DataNode disk capacity does not solve a namespace overloaded with tiny files; consolidation or appropriate table/file formats often do.

## Security: never expose simple mode

A default learning cluster is not strongly authenticated. Anyone with network access may be able to read/write HDFS data or submit YARN work. Keep it bound to localhost or a trusted private network.

Production clusters commonly use:

- **Authentication:** Kerberos.
- **Authorization:** HDFS permissions, ACLs, service-level authorization, and policy tools.
- **Encryption:** TLS in transit and HDFS encryption zones or storage encryption at rest.
- **Network controls:** private subnets, firewalls, gateways, and limited administration.
- **Auditing:** centralized logs, metrics, and retention.

> [!CAUTION]
> HDFS permissions in simple mode are not a substitute for authentication. Never treat a localhost tutorial configuration as production-ready.

## Production features to recognize

| Feature                  | Problem it solves                                                     | Learn now?                             |
| ------------------------ | --------------------------------------------------------------------- | -------------------------------------- |
| NameNode HA              | Removes the single active NameNode as a single service-failure point  | Recognize architecture; practice later |
| Federation               | Scales namespace across multiple NameNodes                            | Later                                  |
| Rack awareness           | Places replicas across failure domains and reduces cross-rack traffic | Understand concept                     |
| Erasure coding           | Reduces storage overhead for suitable cold/large data                 | Later                                  |
| Kerberos secure mode     | Strong identity authentication                                        | Essential before production            |
| Capacity/Fair scheduling | Shares YARN resources among teams and queues                          | Learn after core YARN                  |
| Snapshots                | Point-in-time namespace protection                                    | Useful admin topic                     |
| DistCp                   | Parallel copy between clusters/file systems                           | Useful operational tool                |

## From one node to three nodes

The next lab should use virtual machines or spare computers: one master-capable node and two workers. The goal is to observe real block placement, network transfer, locality, and recovery.

- Use the same Hadoop version and compatible Java 17 on all nodes.
- Give each node a stable hostname and working forward/reverse name resolution.
- Use the same `HADOOP_HOME` and configuration paths where possible.
- Configure passwordless SSH from the control node to workers.
- List workers in `etc/hadoop/workers`.
- Use node-local DataNode storage paths; do not share one NFS directory as if it were separate disks.
- Format the NameNode once, start services, then verify with `hdfs fsck -blocks -locations`.
- Stop one DataNode and observe missing heartbeats and under-replicated blocks.

## Ecosystem map

| Tool            | Use it for                                               | Relationship to Hadoop                                           |
| --------------- | -------------------------------------------------------- | ---------------------------------------------------------------- |
| Hive            | SQL-style analytics and table metadata                   | Queries HDFS/object storage through engines such as Tez or Spark |
| Spark           | General batch, iterative, SQL, and streaming computation | Reads HDFS and can run with YARN                                 |
| HBase           | Low-latency random reads/writes on sparse tables         | Uses HDFS for persistent storage                                 |
| Kafka           | Durable event streaming and ingestion                    | Often feeds pipelines that store/process data later              |
| Airflow / Oozie | Workflow scheduling and dependency management            | Orchestrates jobs; Airflow is common in modern stacks            |
| Ranger          | Central authorization and auditing                       | Adds policy management across Hadoop services                    |
| ZooKeeper       | Distributed coordination                                 | Used by ecosystem services; not a general data store             |

After this handbook, learn Hive SQL and Spark. Hadoop concepts make partitions, file sizes, locality, shuffle, resources, and recovery easier to understand.

## When not to use Hadoop

- The data fits comfortably on one machine and a normal database or Python program is simpler.
- The requirement is millisecond transactional latency.
- You have millions of tiny mutable objects and no compaction plan.
- The team cannot operate distributed infrastructure and a managed cloud service is more appropriate.
- The task needs frequent in-place updates to individual records in files.
