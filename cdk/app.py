#!/usr/bin/env python3

import aws_cdk as cdk
from constructs import Construct
from aws_cdk import (
    aws_rds as rds,
    aws_ec2 as ec2,
    Stack,
    SecretValue,
    CfnOutput
)

class AgenticEtlRdsStack(Stack):
    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # Use default VPC
        vpc = ec2.Vpc.from_lookup(self, "DefaultVPC", is_default=True)
        
        # Create security group for RDS
        security_group = ec2.SecurityGroup(
            self, "RdsSecurityGroup",
            vpc=vpc,
            description="Security group for RDS PostgreSQL",
            security_group_name="agentic-etl-rds-sg"
        )
        
        # Allow PostgreSQL access from VPC
        security_group.add_ingress_rule(
            peer=ec2.Peer.ipv4(vpc.vpc_cidr_block),
            connection=ec2.Port.tcp(5432),
            description="PostgreSQL access from VPC"
        )
        
        # Create RDS subnet group
        subnet_group = rds.SubnetGroup(
            self, "RdsSubnetGroup",
            description="Subnet group for RDS",
            vpc=vpc,
            subnet_group_name="agentic-etl-db-subnet-group",
            vpc_subnets=ec2.SubnetSelection(
                subnet_type=ec2.SubnetType.PUBLIC
            )
        )
        
        # Create RDS PostgreSQL instance
        self.rds_instance = rds.DatabaseInstance(
            self, "PostgresDatabase",
            engine=rds.DatabaseInstanceEngine.postgres(
                version=rds.PostgresEngineVersion.VER_15_4
            ),
            instance_type=ec2.InstanceType.of(
                ec2.InstanceClass.BURSTABLE3,
                ec2.InstanceSize.MICRO
            ),
            database_name="agentic_etl",
            credentials=rds.Credentials.from_generated_secret(
                "postgres",
                secret_name="agentic-etl-db-credentials"
            ),
            vpc=vpc,
            subnet_group=subnet_group,
            security_groups=[security_group],
            allocated_storage=20,
            max_allocated_storage=100,
            storage_encrypted=True,
            backup_retention=cdk.Duration.days(7),
            deletion_protection=False,
            delete_automated_backups=True,
            cloudwatch_logs_exports=["postgresql"],
            publicly_accessible=True  # For testing purposes
        )
        
        # Output important values
        CfnOutput(
            self, "RdsEndpoint",
            value=self.rds_instance.instance_endpoint.hostname,
            description="RDS PostgreSQL endpoint"
        )
        
        CfnOutput(
            self, "DatabaseName",
            value="agentic_etl",
            description="Database name"
        )
        
        CfnOutput(
            self, "SecretName",
            value=self.rds_instance.secret.secret_name,
            description="Secret name containing database credentials"
        )

# CDK App
app = cdk.App()
AgenticEtlRdsStack(app, "AgenticEtlRdsStack",
    env=cdk.Environment(
        account='123456789012',  # Replace with your account ID
        region='us-east-1'       # Replace with your preferred region
    )
)
app.synth()