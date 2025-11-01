import json
import pulumi
import pulumi_aws as aws

def create_dataplatform_role(bucket):
    """
    Creates an IAM role for the application with permissions for S3 and SSM.
    The role can be assumed by ECS Tasks and by users in the AWS account.
    """
    stack = pulumi.get_stack()
    current_identity = aws.get_caller_identity()
    account_id = current_identity.account_id

    # Define the trust policy
    assume_role_policy = aws.iam.get_policy_document(
        statements=[
            # Allows users/roles in your account to assume this role
            aws.iam.GetPolicyDocumentStatementArgs(
                actions=["sts:AssumeRole"],
                principals=[awsiam.GetPolicyDocumentStatementPrincipalArgs(
                    type="AWS",
                    identifiers=[f"arn:aws:iam::{account_id}:root"],
                )],
            ),
        ]
    ).json

    # Define the permissions policy
    permissions_policy = pulumi.Output.all(bucket.arn).apply(lambda args:
        aws.iam.get_policy_document(
            statements=[
                # Allow reading from the specific SSM parameter
                aws.iam.GetPolicyDocumentStatementArgs(
                    actions=["ssm:GetParameter"],
                    resources=[f"arn:aws:ssm:*:{account_id}:parameter/querygov/{stack}/raw_bucket_name"],
                ),
                # Allow read/write access to the specific S3 bucket
                aws.iam.GetPolicyDocumentStatementArgs(
                    actions=[
                        "s3:GetObject",
                        "s3:PutObject",
                        "s3:DeleteObject"
                    ],
                    resources=[f"{args[0]}/*"], # Note the /* for objects
                ),
                # Allow listing the bucket contents
                aws.iam.GetPolicyDocumentStatementArgs(
                    actions=["s3:ListBucket"],
                    resources=[args[0]],
                ),
            ]
        ).json
    )

    # Create the IAM role
    app_role = aws.iam.Role("app-role",
        assume_role_policy=assume_role_policy,
        tags={
            "Environment": stack,
            "Project": "QueryGov-IAC",
        }
    )

    # Attach the permissions policy to the role
    aws.iam.RolePolicy("app-role-policy",
        role=app_role.id,
        policy=permissions_policy
    )

    return app_role