variable "aws_region" { type = string; default = "ap-south-1" }
variable "project_name" { type = string; default = "smartvault" }
variable "bucket_suffix" { type = string; description = "Globally unique lowercase suffix for the S3 bucket" }
