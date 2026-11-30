variable "region" {
  description = "AWS Region for all lab resources."
  type        = string
  default     = "us-east-1"
}

variable "lab_name" {
  description = "Unique name for the resources owned by this Terraform state."
  type        = string

  validation {
    condition     = can(regex("^day16-[a-z0-9]([a-z0-9-]{0,22}[a-z0-9])?$", var.lab_name))
    error_message = "Use a day16- name with lowercase letters, digits and hyphens, up to 30 characters."
  }
}

variable "student_cidr" {
  description = "Public IPv4 of the student, in /32 CIDR notation."
  type        = string

  validation {
    condition     = can(cidrnetmask(var.student_cidr)) && endswith(var.student_cidr, "/32")
    error_message = "Supply one IPv4 address as a /32 CIDR."
  }
}

variable "llm_provider" {
  description = "Provider used by the chatbot."
  type        = string
  default     = "openai"

  validation {
    condition     = contains(["openai", "gemini", "claude", "deepseek", "deepinfra", "openrouter"], var.llm_provider)
    error_message = "Choose openai, gemini, claude, deepseek, deepinfra, or openrouter."
  }
}

variable "llm_model" {
  description = "Model ID for the selected provider."
  type        = string
  default     = "gpt-4.1-mini"
}

variable "deployment" {
  description = "Leave null to provision only foundations. Supply the ECR digest and runtime key ARN to deploy the chatbot."
  type = object({
    image_digest = string
    key_arn      = string
    release      = optional(string, "v1")
    key_kms_arn  = optional(string)
  })
  default = null

  validation {
    condition = var.deployment == null ? true : (
      can(regex("^sha256:[0-9a-f]{64}$", var.deployment.image_digest)) &&
      can(regex("^arn:[^:]+:(ssm|secretsmanager):[^:]+:[0-9]{12}:(parameter/|secret:).+$", var.deployment.key_arn))
    )
    error_message = "Provide a sha256 image digest and the full ARN of an SSM parameter or Secrets Manager secret."
  }
}
