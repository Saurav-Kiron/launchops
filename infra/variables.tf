variable "region" {
  type    = string
  default = "ap-south-1"
}
variable "github_repository" {
  type        = string
  description = "Exact owner/repository, including case"
  default     = "Saurav-Kiron/launchops"
}
variable "allowed_cidr" {
  type        = string
  description = "Your current public IPv4 address followed by /32; HTTP demo access only"
  validation {
    condition     = can(cidrnetmask(var.allowed_cidr)) && var.allowed_cidr != "0.0.0.0/0"
    error_message = "Supply a restricted IPv4 CIDR, for example 203.0.113.10/32."
  }
}
variable "instance_type" {
  type    = string
  default = "t3.small"
}
variable "existing_oidc_provider_arn" {
  type        = string
  default     = ""
  description = "If the account already has GitHub OIDC, supply its ARN instead of creating another."
}
