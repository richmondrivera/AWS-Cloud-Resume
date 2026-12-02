variable "aws_region" {
  description = "AWS region all resources are deployed into"
  type        = string
  default     = "us-east-1"
}


variable "dynamodb_table_name" {
  description = "Name of the DynamoDB table storing the visitor count"
  type        = string
  default     = "cloud-resume-visitor-count"
}


variable "lambda_function_name" {
  description = "Name of the visitor-counter Lambda function"
  type        = string
  default     = "visitor-counter"
}


variable "lambda_runtime" {
  description = "Python runtime version for the Lambda function"
  type        = string
  default     = "python3.12"
}


variable "lambda_handler" {
  description = "Lambda entry point: <filename-without-.py>.<function-name>"
  type        = string
  default     = "lambda_function.lambda_handler"
}


variable "iam_role_name" {
  description = "Name of the IAM role the Lambda function assumes"
  type        = string
  default     = "visitor-counter-lambda-role"
}


variable "api_name" {
  description = "Name of the HTTP API in API Gateway"
  type        = string
  default     = "visitor-counter-api"
}


variable "api_route_key" {
  description = "Route the API exposes to the frontend"
  type        = string
  default     = "GET /count"
}


variable "cors_allow_origins" {
  description = "Origins allowed to call the API from a browser"
  type        = list(string)
  default = [
    "https://richmondrivera.com",
    "https://www.richmondrivera.com",
    "https://d3dwlq73jeic.cloudfront.net",
  ]
}


variable "api_stage_name" {
  description = "API Gateway deployment stage name"
  type        = string
  default     = "$default"
}