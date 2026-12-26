# Install Apache Hadoop on Ubuntu

Single-node / pseudo-distributed setup for learning, practice, and local development.

**Prepared:** July 3, 2026  
**Uses:** Apache Hadoop 3.5.0 + OpenJDK 17  
**Supports:** Ubuntu 22.04, Ubuntu 24.04, and similar Debian-based systems

> [!WARNING]
> This guide is for learning and local development. Do not expose an insecure Hadoop installation to the public internet. Production Hadoop clusters should be secured properly, commonly with Kerberos and controlled networking.

## Contents

1. [What this guide installs](#1-what-this-guide-installs)
2. [Before you start](#2-before-you-start)
3. [Install Java, SSH, and tools](#3-install-java-ssh-and-tools)
4. [Create a Hadoop user](#4-create-a-hadoop-user)
5. [Download and install Hadoop](#5-download-and-install-hadoop)
6. [Set environment variables](#6-set-environment-variables)
7. [Configure SSH login to localhost](#7-configure-ssh-login-to-localhost)
8. [Configure Hadoop XML files](#8-configure-hadoop-xml-files)
9. [Format HDFS and start services](#9-format-hdfs-and-start-services)
10. [Verify with web UIs and a test job](#10-verify-with-web-uis-and-a-test-job)
11. [Stop and restart Hadoop](#11-stop-and-restart-hadoop)
12. [Troubleshooting](#12-troubleshooting)
13. [Quick command reference](#13-quick-command-reference)
14. [Sources](#14-sources)

## 1. What this guide installs

This guide installs Apache Hadoop on one Ubuntu machine in pseudo-distributed mode. Hadoop runs on a single computer, but the main daemons such as NameNode, DataNode, ResourceManager, and NodeManager run as separate Java processes. This is the best beginner setup before moving to a real multi-node cluster.

| Component  | Purpose in this setup                                                         |
| ---------- | ----------------------------------------------------------------------------- |
| HDFS       | Distributed file system layer. On one machine, it stores data blocks locally. |
| MapReduce  | Batch processing framework used to run example jobs.                          |
| YARN       | Resource management layer for running jobs.                                   |
| SSH        | Hadoop start/stop scripts use SSH, even for localhost.                        |
| OpenJDK 17 | Java runtime required for Hadoop 3.5+ server-side usage.                      |

## 2. Before you start

### Recommended system

- Ubuntu 22.04 LTS, Ubuntu 24.04 LTS, or a similar Debian-based Linux system.
- At least 4 GB RAM for basic testing. 8 GB is better if you run jobs frequently.
- At least 10 GB free disk space.
- A terminal with sudo access.
- Internet connection to download packages and Hadoop.

### Version used in this guide

The commands below use Hadoop 3.5.0. If Apache releases a newer stable version later, you can replace 3.5.0 in the commands with the newer version after checking the official Hadoop releases page.

Using a variable makes the commands easier to update later:

```bash
export HADOOP_VERSION=3.5.0
```

## 3. Install Java, SSH, and tools

Hadoop needs Java. SSH tools are used by Hadoop scripts to start and stop daemons, even when all daemons run on localhost.

```bash
sudo apt update
sudo apt upgrade -y
sudo apt install -y openjdk-17-jdk openssh-server openssh-client wget tar pdsh
```

### Start and enable SSH

```bash
sudo systemctl enable --now ssh
sudo systemctl status ssh --no-pager
```

If you are using WSL and `systemctl` does not work, try:

```bash
sudo service ssh start
```

### Check Java

```bash
java -version
readlink -f $(which java)
```

On most Ubuntu x86_64 systems, `JAVA_HOME` will be:

```text
/usr/lib/jvm/java-17-openjdk-amd64
```

## 4. Create a Hadoop user

A dedicated Linux user keeps the installation clean and reduces permission problems. You can skip this for a quick experiment, but using a dedicated user is better.

```bash
sudo adduser hadoop
sudo usermod -aG sudo hadoop
su - hadoop
```

After running `su - hadoop`, continue the remaining commands as the `hadoop` user unless a command begins with `sudo`.

## 5. Download and install Hadoop

Download the Hadoop binary tarball from Apache's mirror/CDN path.

```bash
export HADOOP_VERSION=3.5.0
wget https://dlcdn.apache.org/hadoop/common/hadoop-${HADOOP_VERSION}/hadoop-${HADOOP_VERSION}.tar.gz
```

### Optional but recommended: verify checksum

Apache recommends verifying downloaded releases with a signature or hash. This quick SHA-512 check compares the locally calculated hash with Apache's published value.

```bash
wget https://downloads.apache.org/hadoop/common/hadoop-${HADOOP_VERSION}/hadoop-${HADOOP_VERSION}.tar.gz.sha512
shasum -a 512 hadoop-${HADOOP_VERSION}.tar.gz
cat hadoop-${HADOOP_VERSION}.tar.gz.sha512
```

Compare the hash printed by `shasum` with the value in the `.sha512` file. They should match.

### Extract and move Hadoop

```bash
tar -xzf hadoop-${HADOOP_VERSION}.tar.gz
sudo mv hadoop-${HADOOP_VERSION} /usr/local/hadoop
sudo chown -R hadoop:hadoop /usr/local/hadoop
```

### Create Hadoop storage directories

These directories hold temporary files and the local NameNode/DataNode state for this learning cluster.

```bash
mkdir -p /usr/local/hadoop/tmp
mkdir -p /usr/local/hadoop/hdfs/namenode
mkdir -p /usr/local/hadoop/hdfs/datanode
```

## 6. Set environment variables

Add Hadoop and Java variables to the Hadoop user's shell profile.

```bash
cat >> ~/.bashrc <<'EOF'
# Hadoop environment
export JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64
export HADOOP_HOME=/usr/local/hadoop
export HADOOP_INSTALL=$HADOOP_HOME
export HADOOP_MAPRED_HOME=$HADOOP_HOME
export HADOOP_COMMON_HOME=$HADOOP_HOME
export HADOOP_HDFS_HOME=$HADOOP_HOME
export YARN_HOME=$HADOOP_HOME
export HADOOP_COMMON_LIB_NATIVE_DIR=$HADOOP_HOME/lib/native
export PATH=$PATH:$HADOOP_HOME/bin:$HADOOP_HOME/sbin
export PDSH_RCMD_TYPE=ssh
EOF
source ~/.bashrc
```

Tell Hadoop where Java is. This makes daemon startup reliable even when the process is launched through a non-interactive SSH shell.

```bash
echo 'export JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64' >> $HADOOP_HOME/etc/hadoop/hadoop-env.sh
echo 'export HADOOP_HOME=/usr/local/hadoop' >> $HADOOP_HOME/etc/hadoop/hadoop-env.sh
```

### Check Hadoop command

```bash
hadoop version
```

You should see Hadoop 3.5.0 printed in the terminal.

## 7. Configure SSH login to localhost

Hadoop scripts need passwordless SSH access to localhost.

First test it:

```bash
ssh localhost
exit
```

If it asks for a password, create an SSH key and authorize it:

```bash
ssh-keygen -t rsa -P '' -f ~/.ssh/id_rsa
cat ~/.ssh/id_rsa.pub >> ~/.ssh/authorized_keys
chmod 700 ~/.ssh
chmod 600 ~/.ssh/authorized_keys
ssh localhost
exit
```

> [!TIP]
> If SSH still asks for a password, restart SSH with `sudo systemctl restart ssh` or `sudo service ssh restart` and try again.

## 8. Configure Hadoop XML files

The main Hadoop configuration files are in `$HADOOP_HOME/etc/hadoop`. The following commands overwrite the files with a clean single-node setup.

### 8.1 `core-site.xml`

This sets the default file system to HDFS and selects the temporary directory.

```bash
cat > $HADOOP_HOME/etc/hadoop/core-site.xml <<'EOF'
<configuration>
 <property>
 <name>fs.defaultFS</name>
 <value>hdfs://localhost:9000</value>
 </property>
 <property>
 <name>hadoop.tmp.dir</name>
 <value>/usr/local/hadoop/tmp</value>
 </property>
</configuration>
EOF
```

### 8.2 `hdfs-site.xml`

This configures one replica and tells HDFS where to keep NameNode and DataNode state.

```bash
cat > $HADOOP_HOME/etc/hadoop/hdfs-site.xml <<'EOF'
<configuration>
 <property>
 <name>dfs.replication</name>
 <value>1</value>
 </property>
 <property>
 <name>dfs.namenode.name.dir</name>
 <value>file:///usr/local/hadoop/hdfs/namenode</value>
 </property>
 <property>
 <name>dfs.datanode.data.dir</name>
 <value>file:///usr/local/hadoop/hdfs/datanode</value>
 </property>
</configuration>
EOF
```

### 8.3 `mapred-site.xml`

This tells MapReduce to run on YARN and supplies the MapReduce application classpath.

```bash
cat > $HADOOP_HOME/etc/hadoop/mapred-site.xml <<'EOF'
<configuration>
 <property>
 <name>mapreduce.framework.name</name>
 <value>yarn</value>
 </property>
 <property>
 <name>mapreduce.application.classpath</name>
 <value>$HADOOP_MAPRED_HOME/share/hadoop/mapreduce/*:$HADOOP_MAPRED_HOME/share/hadoop/mapreduce/lib/*</value>
 </property>
</configuration>
EOF
```

### 8.4 `yarn-site.xml`

The environment whitelist allows required variables to reach YARN containers. The value is written across several lines after commas for readability; Hadoop treats the XML text as one value.

```bash
cat > $HADOOP_HOME/etc/hadoop/yarn-site.xml <<'EOF'
<configuration>
 <property>
 <name>yarn.nodemanager.aux-services</name>
 <value>mapreduce_shuffle</value>
 </property>
 <property>
 <name>yarn.nodemanager.env-whitelist</name>
 <value>JAVA_HOME,HADOOP_COMMON_HOME,HADOOP_HDFS_HOME,HADOOP_CONF_DIR,
 CLASSPATH_PREPEND_DISTCACHE,HADOOP_YARN_HOME,HADOOP_HOME,
 PATH,LANG,TZ,HADOOP_MAPRED_HOME</value>
 </property>
</configuration>
EOF
```

### Related filesystem and framework options

| Filesystem                   | URI scheme   | Description                                                |
| ---------------------------- | ------------ | ---------------------------------------------------------- |
| HDFS                         | `hdfs://`    | Hadoop Distributed File System (default)                   |
| Local File System            | `file:///`   | Files stored on the local machine                          |
| Amazon S3                    | `s3a://`     | Store data in Amazon S3 buckets                            |
| Azure Blob Storage           | `wasbs://`   | Azure Blob Storage                                         |
| Azure Data Lake Storage Gen2 | `abfs://`    | Azure Data Lake Storage                                    |
| Google Cloud Storage         | `gs://`      | Google Cloud Storage                                       |
| Alluxio                      | `alluxio://` | Distributed in-memory storage                              |
| CephFS                       | `ceph://`    | Distributed filesystem built on Ceph (connector-dependent) |

| Framework    | Purpose                                         |
| ------------ | ----------------------------------------------- |
| YARN         | Hadoop's native resource manager                |
| Kubernetes   | Container orchestration and resource management |
| Apache Mesos | Cluster resource manager                        |
| Standalone   | Built-in cluster manager (used by Spark)        |
| Slurm        | HPC (High Performance Computing) scheduler      |

### 8.5 `workers`

The worker list tells Hadoop which machines its scripts should control.

```bash
echo "localhost" > $HADOOP_HOME/etc/hadoop/workers
```

## 9. Format HDFS and start services

> [!CAUTION]
> Format the NameNode only the first time you set up Hadoop. Formatting again later can erase HDFS metadata and make existing HDFS data inaccessible.

### Format the NameNode

```bash
hdfs namenode -format
```

### Start HDFS

```bash
start-dfs.sh
```

### Start YARN

```bash
start-yarn.sh
```

### Check running daemons

```bash
jps
```

A healthy single-node setup should show processes similar to:

```text
NameNode
DataNode
SecondaryNameNode
ResourceManager
NodeManager
Jps
```

## 10. Verify with web UIs and a test job

### Open the web interfaces

| Service                 | Local URL              |
| ----------------------- | ---------------------- |
| HDFS NameNode UI        | http://localhost:9870/ |
| YARN ResourceManager UI | http://localhost:8088/ |

### Create HDFS folders

These commands create a user directory, upload Hadoop's XML configuration files, and list the uploaded files.

```bash
hdfs dfs -mkdir -p /user/$USER
hdfs dfs -mkdir -p input
hdfs dfs -put $HADOOP_HOME/etc/hadoop/*.xml input
hdfs dfs -ls input
```

### Run a sample MapReduce job

The example searches the uploaded configuration files for text matching the regular expression `dfs[a-z.]+`.

```bash
hdfs dfs -rm -r -f output
hadoop jar $HADOOP_HOME/share/hadoop/mapreduce/hadoop-mapreduce-examples-${HADOOP_VERSION}.jar grep input output 'dfs[a-z.]+'
hdfs dfs -cat output/*
```

If output appears in the terminal, Hadoop is working.

## 11. Stop and restart Hadoop

### Stop services

```bash
stop-yarn.sh
stop-dfs.sh
```

### Start services again later

```bash
start-dfs.sh
start-yarn.sh
jps
```

## 12. Troubleshooting

| Problem                                          | Likely cause                              | Fix                                                                                           |
| ------------------------------------------------ | ----------------------------------------- | --------------------------------------------------------------------------------------------- |
| `hadoop: command not found`                      | PATH is not loaded                        | Run `source ~/.bashrc`, then `hadoop version`.                                                |
| `JAVA_HOME` is not set                           | Java path not configured                  | Check `readlink -f $(which java)`, then update `~/.bashrc` and `hadoop-env.sh`.               |
| `ssh localhost` asks for password                | No authorized key                         | Run `ssh-keygen`, append `id_rsa.pub` to `authorized_keys`, fix permissions, and restart SSH. |
| `start-dfs.sh` uses rsh or fails with pdsh       | pdsh default is not SSH                   | Add `export PDSH_RCMD_TYPE=ssh` to `~/.bashrc` and source it.                                 |
| NameNode UI not opening                          | NameNode not running                      | Run `jps`, check `$HADOOP_HOME/logs`, and ensure `hdfs namenode -format` was done once.       |
| DataNode missing in `jps`                        | Storage directory or permissions issue    | Run `sudo chown -R hadoop:hadoop /usr/local/hadoop` and check DataNode logs.                  |
| Output directory already exists                  | Hadoop will not overwrite output          | Run `hdfs dfs -rm -r -f output` before re-running the example.                                |
| Connection refused on `localhost:9870` or `8088` | Service not started or firewall/WSL issue | Start services again and check `jps`. On WSL, make sure SSH/service support is working.       |

## 13. Quick command reference

Use this section after you understand the steps above. It is a compact reference, not a replacement for the full guide.

```bash
# Update and install prerequisites
sudo apt update && sudo apt upgrade -y
sudo apt install -y openjdk-17-jdk openssh-server openssh-client wget tar pdsh
sudo systemctl enable --now ssh

# Create and switch to Hadoop user
sudo adduser hadoop
sudo usermod -aG sudo hadoop
su - hadoop

# Download and install Hadoop
export HADOOP_VERSION=3.5.0
wget https://dlcdn.apache.org/hadoop/common/hadoop-${HADOOP_VERSION}/hadoop-${HADOOP_VERSION}.tar.gz
tar -xzf hadoop-${HADOOP_VERSION}.tar.gz
sudo mv hadoop-${HADOOP_VERSION} /usr/local/hadoop
sudo chown -R hadoop:hadoop /usr/local/hadoop

# Load environment, configure files using the detailed guide, then:
hdfs namenode -format
start-dfs.sh
start-yarn.sh
jps
```

## 14. Sources

This guide was prepared using the official Apache Hadoop documentation and release pages:

- Apache Hadoop 3.5.0 documentation - Single Node Setup
- Apache Hadoop releases page - Hadoop Downloads / Releases
- Apache Hadoop Java compatibility page - Hadoop Java Versions
- Apache download mirror page for Hadoop 3.5.0 - Hadoop 3.5.0 binary tarball mirror

**Accessed:** July 3, 2026.
