# Reference RDS definition for the user-administration data (not applied by this run).
variable "environment" { type = string }
variable "db_subnet_group" { type = string }
variable "vpc_security_group_ids" { type = list(string) }

resource "aws_db_instance" "carddemo" {
  identifier                   = "carddemo-${var.environment}"
  engine                       = "postgres"
  engine_version               = "16"
  instance_class               = var.environment == "prod" ? "db.m6g.large" : "db.t4g.micro"
  allocated_storage            = 20
  db_name                      = "carddemo"
  username                     = "carddemo_admin"
  manage_master_user_password  = true # stored in AWS Secrets Manager, never in code
  multi_az                     = var.environment == "prod"
  storage_encrypted            = true
  backup_retention_period      = 7
  performance_insights_enabled = true
  deletion_protection          = var.environment == "prod"
  db_subnet_group_name         = var.db_subnet_group
  vpc_security_group_ids       = var.vpc_security_group_ids
  copy_tags_to_snapshot        = true
}
