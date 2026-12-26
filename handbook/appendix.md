# Appendix - Commands, Configuration, Answers, and References

## A. Daily command cheat sheet

### Start and verify

```bash
start-dfs.sh
start-yarn.sh
mapred --daemon start historyserver
jps
hdfs dfsadmin -report
yarn node -list -all
```

### Stop

```bash
mapred --daemon stop historyserver
stop-yarn.sh
stop-dfs.sh
```

### HDFS essentials

```bash
hdfs dfs -mkdir -p /path
hdfs dfs -put -f localfile /path/
hdfs dfs -ls -h /path
hdfs dfs -head /path/file
hdfs dfs -cat /path/file
hdfs dfs -get -f /path/file ./
hdfs dfs -du -h -s /path
hdfs dfs -count -h -v /path
hdfs dfs -stat '%n %b %o %r %u %g %a' /path/file
hdfs dfs -rm -r -f /path/output
hdfs fsck /path -files -blocks -locations
```

These commands cover the daily cycle: create, upload, inspect, download, measure, validate, and clean up HDFS data.

### YARN essentials

```bash
yarn node -list -all
yarn application -list -appStates ALL
yarn application -status APPLICATION_ID
yarn logs -applicationId APPLICATION_ID
yarn application -kill APPLICATION_ID
```

### Configuration essentials

```bash
hdfs getconf -confKey fs.defaultFS
hdfs getconf -confKey dfs.replication
hdfs getconf -confKey dfs.blocksize
yarn getconf -confKey yarn.nodemanager.resource.memory-mb
yarn getconf -confKey yarn.scheduler.maximum-allocation-mb
```

## B. Configuration templates

Replace `YOUR_USERNAME` and confirm paths before using these templates. XML files must contain exactly one outer `<configuration>` element.

### `core-site.xml`

```xml
<configuration>
 <property>
 <name>fs.defaultFS</name>
 <value>hdfs://localhost:9000</value>
 </property>
 <property>
 <name>hadoop.tmp.dir</name>
 <value>file:///home/YOUR_USERNAME/hadoop_tmp</value>
 </property>
</configuration>
```

### `hdfs-site.xml`

```xml
<configuration>
 <property>
 <name>dfs.replication</name>
 <value>1</value>
 </property>
 <property>
 <name>dfs.namenode.name.dir</name>
 <value>file:///home/YOUR_USERNAME/hadoop_data/hdfs/namenode</value>
 </property>
 <property>
 <name>dfs.datanode.data.dir</name>
 <value>file:///home/YOUR_USERNAME/hadoop_data/hdfs/datanode</value>
 </property>
</configuration>
```

### `mapred-site.xml`

```xml
<configuration>
 <property>
 <name>mapreduce.framework.name</name>
 <value>yarn</value>
 </property>
 <property>
 <name>mapreduce.application.classpath</name>
 <value>$HADOOP_MAPRED_HOME/share/hadoop/mapreduce/*:$HADOOP_MAPRED_HOME/share/hadoop/mapreduce/lib/*</value>
 </property>
 <property>
 <name>mapreduce.jobhistory.address</name>
 <value>localhost:10020</value>
 </property>
 <property>
 <name>mapreduce.jobhistory.webapp.address</name>
 <value>localhost:19888</value>
 </property>
</configuration>
```

### `yarn-site.xml`

```xml
<configuration>
 <property>
 <name>yarn.resourcemanager.hostname</name>
 <value>localhost</value>
 </property>
 <property>
 <name>yarn.nodemanager.aux-services</name>
 <value>mapreduce_shuffle</value>
 </property>
 <property>
 <name>yarn.nodemanager.env-whitelist</name>
 <value>JAVA_HOME,HADOOP_COMMON_HOME,HADOOP_HDFS_HOME,HADOOP_CONF_DIR,CLASSPATH_PREPEND_DISTCACHE,HADOOP_YARN_HOME,HADOOP_HOME,PATH,LANG,TZ,HADOOP_MAPRED_HOME</value>
 </property>
</configuration>
```

## C. Checkpoint answer key

### Checkpoint 1

HDFS stores distributed blocks; YARN allocates resources and launches containers; MapReduce performs parallel key-value batch processing. Pseudo-distributed mode runs real daemons. SecondaryNameNode checkpoints metadata; it is not a hot standby. Hadoop 3.5.x server processes require JDK 17.

### Checkpoint 2

Clients obtain block locations from the NameNode and transfer data directly with DataNodes. File size is actual bytes, block size is the logical split/storage boundary, and replication factor is the number of copies. Small files increase metadata and task overhead. `hdfs dfs -du` shows logical and replicated space columns. Simple-mode identity is not strongly authenticated.

### Checkpoint 3

ResourceManager allocates cluster-wide resources; an ApplicationMaster coordinates one application. A container is a resource allocation on a NodeManager. Output directories must not already exist. Shuffle partitions, transfers, sorts, and groups mapper output. A naive average combiner loses count information and can produce incorrect results.

### Checkpoint 4

Local pipeline testing isolates application logic from cluster problems. `-files` localizes scripts/resources to task directories. Set `mapreduce.job.reduces=0` for map-only Streaming. Java mapper output types are declared by Mapper generics and job configuration. Counting malformed rows makes data quality visible.

### Checkpoint 5

Daemon logs diagnose cluster services; `yarn logs` diagnoses application containers. Start with `jps` when a UI is unreachable. Reformatting changes the namespace cluster ID while old DataNode metadata remains. Heap must leave room inside container memory. HDFS capacity and local disk capacity are separate.

## D. Official references

The handbook is based primarily on official Apache Hadoop documentation for version 3.5.0. Documentation can change, so use versioned pages when checking exact configuration and commands.

- Apache Hadoop 3.5.0 documentation: https://hadoop.apache.org/docs/r3.5.0/
- Hadoop 3.5.0 single-node setup: https://hadoop.apache.org/docs/r3.5.0/hadoop-project-dist/hadoop-common/SingleCluster.html
- HDFS architecture: https://hadoop.apache.org/docs/r3.5.0/hadoop-project-dist/hadoop-hdfs/HdfsDesign.html
- FileSystem shell: https://hadoop.apache.org/docs/r3.5.0/hadoop-project-dist/hadoop-common/FileSystemShell.html
- MapReduce tutorial: https://hadoop.apache.org/docs/r3.5.0/hadoop-mapreduce-client/hadoop-mapreduce-client-core/MapReduceTutorial.html
- Hadoop Streaming: https://hadoop.apache.org/docs/r3.5.0/hadoop-streaming/HadoopStreaming.html
- YARN architecture: https://hadoop.apache.org/docs/r3.5.0/hadoop-yarn/hadoop-yarn-site/YARN.html
- Hadoop Java versions: https://cwiki.apache.org/confluence/spaces/HADOOP/pages/100827883/Hadoop+Java+Versions
- Hadoop 3.5.0 release announcement: https://hadoop.apache.org/release/3.5.0.html

## Suggested reading order

| Read               | Purpose                                                                                             |
| ------------------ | --------------------------------------------------------------------------------------------------- |
| Single-node setup  | Compare environment, XML configuration, SSH, and start/stop sequence with official instructions.    |
| HDFS architecture  | Deepen understanding of blocks, replication, heartbeats, block reports, safe mode, and checkpoints. |
| FileSystem shell   | Look up exact flags and exit behavior while writing scripts.                                        |
| MapReduce tutorial | Move from WordCount to counters, input splits, partitioning, job configuration, and task execution. |
| Hadoop Streaming   | Study command ordering, file localization, custom key/value parsing, and Streaming counters.        |
| YARN architecture  | Review ResourceManager, NodeManager, ApplicationMaster, and container responsibilities.             |

**Final advice:** spend more time running jobs, reading counters, and repairing failures than collecting notes. When you can predict what Hadoop will do before running a command, you have moved from memorization to understanding.
