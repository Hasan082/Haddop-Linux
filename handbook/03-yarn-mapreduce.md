# 03 - YARN and MapReduce

## YARN in plain language

YARN separates cluster-wide resource management from application-specific job logic.

- **ResourceManager:** global allocator and application entry point.
- **NodeManager:** agent on each machine; launches containers and reports resource use.
- **ApplicationMaster:** one per application; requests resources, schedules tasks, and tracks progress.
- **Container:** a resource allocation on a NodeManager, primarily memory and virtual cores, in which a task or service runs.

## One application from submission to completion

1. The client submits application files, configuration, and resource requirements to the ResourceManager.
2. The ResourceManager allocates a first container for the ApplicationMaster.
3. The ApplicationMaster starts and requests more containers for tasks.
4. NodeManagers launch task containers and report status.
5. The ApplicationMaster tracks progress, retries failed tasks when supported, and reports final status.
6. The client and web UI display progress; the history server retains completed MapReduce details.

## Essential YARN commands

```bash
# Nodes registered with YARN
yarn node -list -all

# Running applications
yarn application -list

# All application states
yarn application -list -appStates ALL

# Detailed status - replace the ID
yarn application -status application_XXXXXXXXXXXX_0001

# Aggregated logs - replace the ID
yarn logs -applicationId application_XXXXXXXXXXXX_0001

# Terminate a stuck application
yarn application -kill application_XXXXXXXXXXXX_0001

# Queue information
yarn queue -status default
```

Use the node and application commands first when diagnosing scheduling. Status and logs then narrow the problem to one application.

## Resource sizing on one node

YARN resources must fit inside physical RAM and CPU. Leave memory for the operating system, NameNode, DataNode, and Java overhead.

```bash
# Inspect the current resource settings
hdfs getconf -confKey yarn.nodemanager.resource.memory-mb
yarn getconf -confKey yarn.scheduler.minimum-allocation-mb
yarn getconf -confKey yarn.scheduler.maximum-allocation-mb
grep MemTotal /proc/meminfo
nproc
```

On a 16 GiB learning laptop, 6-8 GiB might be allocated to YARN, but observe actual usage with `free -h`, `top`, or `htop` instead of copying a number blindly.

## The MapReduce path

```text
Input split -> Map -> optional Combiner -> Shuffle and sort -> Reduce -> output
```

A mapper reads input records and emits intermediate key-value pairs. Hadoop partitions mapper output, transfers it to reducers, sorts it by key, and groups values. A reducer receives one key and an iterable of its values.

```text
Input:    (k1, v1)
Map:      (k1, v1) -> zero or more (k2, v2)
Combine:  optional local aggregation of (k2, v2)
Shuffle:  partition, transfer, sort, group by k2
Reduce:   (k2, [v2, v2, ...]) -> zero or more (k3, v3)
Output:   files written by reducers, or mappers in a map-only job
```

### Word count by hand

Input:

```text
red blue red
blue green
```

Mappers emit `(red,1) (blue,1) (red,1)` and `(blue,1) (green,1)`. Shuffle and sort groups `blue -> [1,1]`, `green -> [1]`, and `red -> [1,1]`. Reducers produce `blue 2`, `green 1`, and `red 2`.

## The shuffle

The shuffle is often expensive because intermediate data may be written to disk, transferred, sorted, and merged.

- **Combiner:** safe local aggregation before network transfer. It is an optimization and is not guaranteed to run.
- **Partitioner:** decides which reducer receives a key. Equal keys must reach the same reducer.
- **Skew:** hot keys can overload one reducer while others finish early.
- **Reducer count:** too few limits parallelism; too many create scheduling overhead and many small output files.

A combiner must be safe when executed zero times, once, or multiple times. Sum is usually safe. Naive average is unsafe unless enough state, such as `(sum,count)`, is emitted.

## Input splits are not exactly HDFS blocks

An HDFS block is a storage concept. An input split is a MapReduce processing concept created by the InputFormat. They are often similar because locality is useful, but they are not identical. One map task normally processes one input split.

## Built-in example job

```bash
# Create local input
mkdir -p ~/hadoop-labs/builtin
printf 'red blue red\nblue green\n' > ~/hadoop-labs/builtin/words.txt

# Put it in HDFS
hdfs dfs -mkdir -p /user/$USER/labs/builtin/input
hdfs dfs -put -f ~/hadoop-labs/builtin/words.txt /user/$USER/labs/builtin/input/

# Remove old output because Hadoop will not overwrite an existing output directory
hdfs dfs -rm -r -f /user/$USER/labs/builtin/wordcount-output

# Run the included WordCount example
hadoop jar "$HADOOP_HOME/share/hadoop/mapreduce/hadoop-mapreduce-examples-3.5.0.jar" wordcount /user/$USER/labs/builtin/input /user/$USER/labs/builtin/wordcount-output

# Inspect output
hdfs dfs -ls /user/$USER/labs/builtin/wordcount-output
hdfs dfs -cat /user/$USER/labs/builtin/wordcount-output/part-r-*
```

Refresh the ResourceManager UI while the job runs. Inspect attempts, counters, and logs, not only the final output.

## Output directories and counters

- `_SUCCESS` is an empty success marker.
- `part-r-00000` is output from reducer 0.
- `part-m-00000` is output from a map-only job.
- Multiple part files mean multiple successful reducers or mappers.

Counters expose input records, map output records, shuffle bytes, HDFS bytes, and spills. Compare `MAP_INPUT_RECORDS` with `MAP_OUTPUT_RECORDS`, `MAP_OUTPUT_BYTES` with `REDUCE_SHUFFLE_BYTES`, and inspect `SPILLED_RECORDS` for sort/merge pressure. Use custom counters for malformed rows, missing fields, and filtered rows.

## Checkpoint 3

- What is the difference between ResourceManager and ApplicationMaster?
- What is a YARN container?
- Why must a MapReduce output directory be absent before submission?
- What happens during shuffle and sort?
- Why can average be unsafe as a naive combiner?
