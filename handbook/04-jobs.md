# 04 - Write and Run Real Jobs

## Java WordCount

Java exposes the native MapReduce API: configure a `Job`, choose mapper and reducer classes, declare key/value types, set paths, and wait for completion.

### `WordCount.java`

```java
import java.io.IOException;
import java.util.StringTokenizer;
import org.apache.hadoop.conf.Configuration;
import org.apache.hadoop.fs.Path;
import org.apache.hadoop.io.IntWritable;
import org.apache.hadoop.io.Text;
import org.apache.hadoop.mapreduce.Job;
import org.apache.hadoop.mapreduce.Mapper;
import org.apache.hadoop.mapreduce.Reducer;
import org.apache.hadoop.mapreduce.lib.input.FileInputFormat;
import org.apache.hadoop.mapreduce.lib.output.FileOutputFormat;

public class WordCount {
    public static class TokenizerMapper
            extends Mapper<Object, Text, Text, IntWritable> {
        private static final IntWritable ONE = new IntWritable(1);
        private final Text word = new Text();

        @Override
        public void map(Object key, Text value, Context context)
                throws IOException, InterruptedException {
            StringTokenizer tokens = new StringTokenizer(value.toString());
            while (tokens.hasMoreTokens()) {
                word.set(tokens.nextToken().toLowerCase());
                context.write(word, ONE);
            }
        }
    }

    public static class SumReducer
            extends Reducer<Text, IntWritable, Text, IntWritable> {
        private final IntWritable result = new IntWritable();

        @Override
        public void reduce(Text key, Iterable<IntWritable> values, Context context)
                throws IOException, InterruptedException {
            int sum = 0;
            for (IntWritable value : values) {
                sum += value.get();
            }
            result.set(sum);
            context.write(key, result);
        }
    }

    public static void main(String[] args) throws Exception {
        if (args.length != 2) {
            System.err.println("Usage: WordCount <input> <output>");
            System.exit(2);
        }

        Configuration conf = new Configuration();
        Job job = Job.getInstance(conf, "word count");
        job.setJarByClass(WordCount.class);
        job.setMapperClass(TokenizerMapper.class);
        job.setCombinerClass(SumReducer.class);
        job.setReducerClass(SumReducer.class);
        job.setOutputKeyClass(Text.class);
        job.setOutputValueClass(IntWritable.class);

        FileInputFormat.addInputPath(job, new Path(args[0]));
        FileOutputFormat.setOutputPath(job, new Path(args[1]));
        System.exit(job.waitForCompletion(true) ? 0 : 1);
    }
}
```

### Compile, package, and run

The first commands compile against Hadoop's classpath and package the class files. The HDFS commands prepare input and remove stale output because Hadoop will not overwrite an existing output directory.

```bash
mkdir -p ~/hadoop-labs/java-wordcount/src ~/hadoop-labs/java-wordcount/classes
cd ~/hadoop-labs/java-wordcount
nano src/WordCount.java

# Compile against Hadoop's classpath
javac -classpath "$(hadoop classpath)" -d classes src/WordCount.java

# Build a JAR
jar -cvf wordcount.jar -C classes .
jar -tf wordcount.jar

# Prepare input
printf 'Hadoop Hadoop HDFS\nYARN MapReduce Hadoop\n' > input.txt
hdfs dfs -mkdir -p /user/$USER/labs/java-wordcount/input
hdfs dfs -put -f input.txt /user/$USER/labs/java-wordcount/input/
hdfs dfs -rm -r -f /user/$USER/labs/java-wordcount/output

# Submit
hadoop jar wordcount.jar WordCount /user/$USER/labs/java-wordcount/input /user/$USER/labs/java-wordcount/output
hdfs dfs -cat /user/$USER/labs/java-wordcount/output/part-r-*
```

### Java elements to understand

| Code element                                | Meaning                                                   |
| ------------------------------------------- | --------------------------------------------------------- |
| `Mapper<Object,Text,Text,IntWritable>`      | Input key/value types, then mapper output key/value types |
| `context.write(word, ONE)`                  | Emits an intermediate key-value pair                      |
| `Reducer<Text,IntWritable,...>`             | Receives a word and all integer values for that word      |
| `setCombinerClass`                          | Requests local pre-aggregation using safe sum logic       |
| `setOutputKeyClass` / `setOutputValueClass` | Declares final output serialization types                 |
| `FileInputFormat` / `FileOutputFormat`      | Defines HDFS input and output paths                       |
| `waitForCompletion(true)`                   | Submits, prints progress, and returns success/failure     |

## Hadoop Streaming with Python

Streaming launches mapper and reducer executables. Hadoop feeds line-oriented input to standard input and reads tab-separated output from standard output.

### `mapper.py`

```python
#!/usr/bin/env python3
import re
import sys

for line in sys.stdin:
    for word in re.findall(r"[A-Za-z0-9']+", line.lower()):
        print(f"{word}\t1")
```

### `reducer.py`

```python
#!/usr/bin/env python3
import sys

current_word = None
current_total = 0

for line in sys.stdin:
    word, count_text = line.rstrip("\n").split("\t", 1)
    count = int(count_text)
    if word == current_word:
        current_total += count
    else:
        if current_word is not None:
            print(f"{current_word}\t{current_total}")
        current_word = word
        current_total = count

if current_word is not None:
    print(f"{current_word}\t{current_total}")
```

### Test locally first

The local `sort` simulates Hadoop's shuffle ordering. This catches parsing and aggregation errors before YARN adds cluster variables.

```bash
mkdir -p ~/hadoop-labs/python-streaming
cd ~/hadoop-labs/python-streaming
nano mapper.py
nano reducer.py
chmod +x mapper.py reducer.py
printf 'red blue red\nblue green\n' > input.txt
cat input.txt | ./mapper.py | sort | ./reducer.py
```

### Submit the Streaming job

`-files` copies the scripts into each task working directory. The names after `-mapper` and `-reducer` refer to those localized files.

```bash
cd ~/hadoop-labs/python-streaming
hdfs dfs -mkdir -p /user/$USER/labs/python-streaming/input
hdfs dfs -put -f input.txt /user/$USER/labs/python-streaming/input/
hdfs dfs -rm -r -f /user/$USER/labs/python-streaming/output
mapred streaming -files mapper.py,reducer.py -input /user/$USER/labs/python-streaming/input -output /user/$USER/labs/python-streaming/output -mapper mapper.py -reducer reducer.py
hdfs dfs -cat /user/$USER/labs/python-streaming/output/part-*
```

## Map-only jobs

A cleaning or filtering transformation can use zero reducers, avoiding shuffle entirely.

```bash
mapred streaming -D mapreduce.job.reduces=0 -files cleaner.py -input /data/raw -output /data/clean -mapper cleaner.py
```

## Project 1 - product sales totals

Goal: read CSV sales records and calculate revenue per product while counting malformed rows.

### `sales.csv`

```text
date,product,quantity,unit_price,country
2026-07-01,Keyboard,2,45.50,BD
2026-07-01,Mouse,3,18.00,BD
2026-07-02,Keyboard,1,45.50,US
2026-07-02,Monitor,2,210.00,BD
2026-07-03,Mouse,5,18.00,IN
```

### `sales_mapper.py`

```python
#!/usr/bin/env python3
import csv
import sys

reader = csv.reader(sys.stdin)
for row in reader:
    if not row or row[0] == "date":
        continue
    try:
        _, product, quantity, unit_price, _ = row
        revenue = int(quantity) * float(unit_price)
        print(f"{product}\t{revenue:.2f}")
    except (ValueError, IndexError):
        print("reporter:counter=Sales,MalformedRows,1", file=sys.stderr)
```

### `sales_reducer.py`

```python
#!/usr/bin/env python3
import sys

current_product = None
revenue_total = 0.0

for line in sys.stdin:
    product, amount_text = line.rstrip("\n").split("\t", 1)
    amount = float(amount_text)
    if product == current_product:
        revenue_total += amount
    else:
        if current_product is not None:
            print(f"{current_product}\t{revenue_total:.2f}")
        current_product = product
        revenue_total = amount

if current_product is not None:
    print(f"{current_product}\t{revenue_total:.2f}")
```

### Run Project 1

Test the scripts locally first, then run the same logic through HDFS and YARN. Expected totals are Keyboard 136.50, Monitor 420.00, and Mouse 144.00.

```bash
mkdir -p ~/hadoop-labs/sales && cd ~/hadoop-labs/sales
# Create sales.csv, sales_mapper.py and sales_reducer.py from the code above
chmod +x sales_mapper.py sales_reducer.py
# Local correctness test
cat sales.csv | ./sales_mapper.py | sort | ./sales_reducer.py
# HDFS and YARN run
hdfs dfs -mkdir -p /user/$USER/projects/sales/input
hdfs dfs -put -f sales.csv /user/$USER/projects/sales/input/
hdfs dfs -rm -r -f /user/$USER/projects/sales/output
mapred streaming -files sales_mapper.py,sales_reducer.py -input /user/$USER/projects/sales/input -output /user/$USER/projects/sales/output -mapper sales_mapper.py -reducer sales_reducer.py
hdfs dfs -cat /user/$USER/projects/sales/output/part-*
```

Find the custom `Sales / MalformedRows` counter in the YARN UI.

## Project 2 - web log status analysis

Goal: count HTTP status codes and total bytes by status from an Apache-style access log.

### `access.log`

```text
127.0.0.1 - - [10/Jul/2026:12:00:01 +0600] "GET /index.html HTTP/1.1" 200 1024
127.0.0.1 - - [10/Jul/2026:12:00:02 +0600] "GET /api/items HTTP/1.1" 200 2048
127.0.0.1 - - [10/Jul/2026:12:00:03 +0600] "GET /missing HTTP/1.1" 404 256
127.0.0.1 - - [10/Jul/2026:12:00:04 +0600] "POST /api/order HTTP/1.1" 500 512
```

### `log_mapper.py`

```python
#!/usr/bin/env python3
import re
import sys

pattern = re.compile(r'"[A-Z]+\s+\S+\s+HTTP/[^\"]+"\s+(\d{3})\s+(\d+|-)')
for line in sys.stdin:
    match = pattern.search(line)
    if not match:
        print("reporter:counter=WebLog,MalformedRows,1", file=sys.stderr)
        continue
    status, byte_text = match.groups()
    byte_count = 0 if byte_text == "-" else int(byte_text)
    print(f"{status}\t1,{byte_count}")
```

### `log_reducer.py`

```python
#!/usr/bin/env python3
import sys

current_status = None
request_total = 0
byte_total = 0

for line in sys.stdin:
    status, payload = line.rstrip("\n").split("\t", 1)
    count_text, byte_text = payload.split(",", 1)
    count = int(count_text)
    size = int(byte_text)
    if status == current_status:
        request_total += count
        byte_total += size
    else:
        if current_status is not None:
            print(f"{current_status}\trequests={request_total}\tbytes={byte_total}")
        current_status = status
        request_total = count
        byte_total = size

if current_status is not None:
    print(f"{current_status}\trequests={request_total}\tbytes={byte_total}")
```

### Extensions

- Count requests per endpoint.
- Group statuses into 2xx, 3xx, 4xx, and 5xx classes.
- Calculate traffic per hour.
- Detect top client IP addresses.
- Filter bots by user-agent and compare results.
- Generate separate valid and malformed outputs using MultipleOutputs in Java or a second cleaning stage.

## Checkpoint 4

- Why should Streaming scripts be tested with a local Unix pipeline first?
- What does `-files` do?
- How do you make a map-only Streaming job?
- Which part of Java WordCount defines mapper output types?
- Why should malformed input be counted rather than silently ignored?
