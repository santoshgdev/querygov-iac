"""A Python Pulumi program"""

import pulumi

from storage.s3 import create_raw_layer_bucket

main_bucket = create_raw_layer_bucket()

pulumi.export("bucket_name", main_bucket.id)
