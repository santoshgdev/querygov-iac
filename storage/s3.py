import pulumi
import pulumi_aws as aws

from utils.entities.constants import PROJECT


def create_raw_layer_bucket():
    """Create raw layer s3 bucket the modern, secure way."""
    stack = pulumi.get_stack()
    bucket_name = f"querygov-raw-{stack}"

    bucket = aws.s3.Bucket(
        bucket_name,
        tags={"environment": stack, "project": PROJECT},
    )

    ownership_controls = aws.s3.BucketOwnershipControls(
        f"{bucket_name}-ownership-controls",
        bucket=bucket.id,
        rule=aws.s3.BucketOwnershipControlsRuleArgs(
            object_ownership="BucketOwnerEnforced",
        ),
        opts=pulumi.ResourceOptions(depends_on=[bucket]),
    )

    public_access_block = aws.s3.BucketPublicAccessBlock(
        f"{bucket_name}-public-access-block",
        bucket=bucket.id,
        block_public_acls=True,
        block_public_policy=True,
        ignore_public_acls=True,
        restrict_public_buckets=True,
        opts=pulumi.ResourceOptions(depends_on=[ownership_controls]),
    )

    # Store the bucket name in SSM Parameter Store
    aws.ssm.Parameter(
        f"raw-bucket-name-parameter",
        name=f"/querygov/{stack}/s3/raw",
        type="String",
        value=bucket.id,
    )

    return bucket
