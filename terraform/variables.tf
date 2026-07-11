variable "aws_region" {
  description = "AWS region to deploy into"
  type        = string
  default     = "eu-west-2" # London
}

variable "project" {
  description = "Project name used for tagging/naming"
  type        = string
  default     = "aims-university"
}

variable "instance_type" {
  description = "EC2 instance size"
  type        = string
  default     = "t3.small"
}

variable "container_image" {
  description = "Container image to run on the instance"
  type        = string
  default     = "ghcr.io/sufyanwithcode/aims-university-portal:latest"
}

variable "ssh_ingress_cidr" {
  description = "CIDR allowed to SSH (lock this to your IP!)"
  type        = string
  default     = "0.0.0.0/0"
}

variable "key_name" {
  description = "Existing EC2 key pair name for SSH (optional)"
  type        = string
  default     = ""
}
