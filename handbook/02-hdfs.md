# 02 - HDFS: The Most Important 20%

## HDFS in plain language

HDFS is designed for large, sequential data access and high throughput. Files are split into large blocks stored on DataNodes, while the NameNode keeps the namespace and the mapping from files to blocks and DataNodes.

- **Large files:** HDFS works best when files are large enough to use a small number of large blocks.
- **Write once, read many:** files are normally written sequentially, closed, and read many times.
- **Failure is expected:** heartbeats and block reports let the NameNode detect unavailable DataNodes.
- **Data locality:** processing is scheduled near blocks when possible.

## Read and write paths

### Reading

1. The client asks the NameNode for block locations.
2. The NameNode returns DataNodes holding replicas.
3. The client reads directly from a nearby DataNode.
4. The next block may come from another DataNode.
5. File data does not stream through the NameNode.

### Writing

1. The client asks the NameNode to create a file.
2. The NameNode checks namespace, permissions, and target path.
3. The NameNode chooses DataNodes according to replication policy.
4. The client streams packets to the first DataNode, which forwards them through the pipeline.
5. Acknowledgements return through the pipeline; the process repeats for each block.

On a one-node cluster with replication 1, the pipeline has one DataNode, but the control flow is the same.

## Blocks, replication, and disk use

A block is the unit HDFS uses for storage and parallel processing. A file smaller than one block does not automatically consume the entire block size on disk. Block size is primarily a logical maximum and splitting boundary; replication is the number of copies.

```bash
# Ask the running cluster for its configured block size
hdfs getconf -confKey dfs.blocksize

# Show file metadata including block size and replication
hdfs dfs -stat 'name=%n size=%b blockSize=%o replication=%r owner=%u group=%g' /path/to/file

# Show blocks and their locations
hdfs fsck /path/to/file -files -blocks -locations
```

The first command reveals the configured split boundary. The second shows selected file metadata. The third helps inspect physical block placement and replica locations.

## The small-files problem

One million tiny files are usually worse than a small number of large files with the same total bytes. Every file and block needs NameNode metadata, and tiny files create excessive map-task scheduling overhead. Combine tiny records into larger partitioned files when possible.

> **80/20 performance rule:** inspect file sizes before tuning memory or obscure settings.

## Local paths versus HDFS paths

`/home/user/data.txt` and `/user/user/data.txt` belong to unrelated namespaces. Plain `ls`, `cp`, and `rm` operate locally; commands prefixed with `hdfs dfs` or `hadoop fs` operate on Hadoop-compatible file systems.

| Goal               | Local Linux       | HDFS                        |
| ------------------ | ----------------- | --------------------------- |
| List               | `ls -lh ~/data`   | `hdfs dfs -ls -h /data`     |
| Create directory   | `mkdir -p ~/data` | `hdfs dfs -mkdir -p /data`  |
| Copy into          | `cp file ~/data/` | `hdfs dfs -put file /data/` |
| Read               | `cat ~/data/file` | `hdfs dfs -cat /data/file`  |
| Delete recursively | `rm -rf ~/data`   | `hdfs dfs -rm -r /data`     |

## Create your HDFS workspace

The `-p` option creates missing parent directories. Explicit absolute paths make the namespace easier to reason about while learning.

```bash
hdfs dfs -mkdir -p /user/$USER
hdfs dfs -mkdir -p /user/$USER/labs/input
hdfs dfs -mkdir -p /user/$USER/labs/output
hdfs dfs -ls /
hdfs dfs -ls /user/$USER
```

## Commands that matter most

| Command                    | Purpose                              | Example                                 |
| -------------------------- | ------------------------------------ | --------------------------------------- |
| `-ls`                      | List files and directories           | `hdfs dfs -ls -h /data`                 |
| `-mkdir -p`                | Create directory tree                | `hdfs dfs -mkdir -p /data/raw`          |
| `-put` / `-copyFromLocal`  | Upload local files                   | `hdfs dfs -put sales.csv /data/raw/`    |
| `-get` / `-copyToLocal`    | Download from HDFS                   | `hdfs dfs -get /data/result ./result`   |
| `-cat` / `-head` / `-tail` | Inspect text data                    | `hdfs dfs -head /data/raw/file`         |
| `-cp` / `-mv`              | Copy or rename inside HDFS           | `hdfs dfs -mv /data/a /data/b`          |
| `-rm -r -skipTrash`        | Delete recursively                   | `hdfs dfs -rm -r /tmp/job-output`       |
| `-du -h -s`                | Measure content and replicated space | `hdfs dfs -du -h -s /data`              |
| `-count -h -v`             | Count directories, files, and bytes  | `hdfs dfs -count -h -v /data`           |
| `-chmod` / `-chown`        | Manage permissions and ownership     | `hdfs dfs -chmod -R 750 /data/team`     |
| `-setrep`                  | Change replication factor            | `hdfs dfs -setrep -w 2 /data/file`      |
| `-stat`                    | Print selected metadata              | `hdfs dfs -stat '%n %b %r' /data/file`  |
| `-test`                    | Use HDFS checks in scripts           | `hdfs dfs -test -e /data/file; echo $?` |

## HDFS command lab

This lab uploads, inspects, copies, renames, downloads, and measures small sample files.

```bash
mkdir -p ~/hadoop-labs/hdfs
cd ~/hadoop-labs/hdfs
printf 'hadoop stores big data\nhdfs stores blocks\nyarn runs containers\n' > notes.txt
printf 'alpha,beta,gamma\n1,2,3\n' > sample.csv
hdfs dfs -mkdir -p /user/$USER/labs/hdfs/raw
hdfs dfs -put -f notes.txt sample.csv /user/$USER/labs/hdfs/raw/
hdfs dfs -ls -h /user/$USER/labs/hdfs/raw
hdfs dfs -cat /user/$USER/labs/hdfs/raw/notes.txt
hdfs dfs -head /user/$USER/labs/hdfs/raw/sample.csv
hdfs dfs -du -h /user/$USER/labs/hdfs/raw
hdfs dfs -count -h -v /user/$USER/labs/hdfs/raw
hdfs dfs -cp /user/$USER/labs/hdfs/raw/notes.txt /user/$USER/labs/hdfs/raw/notes-copy.txt
hdfs dfs -mv /user/$USER/labs/hdfs/raw/notes-copy.txt /user/$USER/labs/hdfs/raw/notes-renamed.txt
hdfs dfs -stat 'file=%n size=%b repl=%r owner=%u:%g perm=%a' /user/$USER/labs/hdfs/raw/notes.txt
mkdir -p downloaded
hdfs dfs -get -f /user/$USER/labs/hdfs/raw/notes.txt downloaded/
cat downloaded/notes.txt
```

## Permissions are useful but not authentication

HDFS permissions resemble Unix owner/group/other permissions. In simple mode, the client usually tells Hadoop its user name without strong identity verification. Permissions help in a private learning cluster, but do not secure an internet-exposed cluster.

```bash
hdfs dfs -ls /user/$USER/labs/hdfs
hdfs dfs -chmod 750 /user/$USER/labs/hdfs/raw
hdfs dfs -chmod 640 /user/$USER/labs/hdfs/raw/notes.txt
hdfs dfs -chown $USER:$USER /user/$USER/labs/hdfs/raw/notes.txt
hdfs dfs -getfacl /user/$USER/labs/hdfs/raw/notes.txt
```

## Administration commands

```bash
# Cluster capacity and DataNode status
hdfs dfsadmin -report

# Safe mode state
hdfs dfsadmin -safemode get

# File-system consistency report
hdfs fsck / -files -blocks -locations

# Print NameNode-related configuration
hdfs getconf -namenodes
hdfs getconf -secondaryNameNodes
hdfs getconf -confKey dfs.replication
```

Safe mode is normal during startup while the NameNode waits for enough block reports. Diagnose a persistent safe-mode state before forcing it off.

## Checkpoint 2

- Why does file data not pass through the NameNode?
- What is the difference between file size, block size, and replication factor?
- Why are many tiny files harmful?
- What command shows logical content size and replicated disk consumption?
- Why are HDFS permissions not sufficient security in simple mode?
