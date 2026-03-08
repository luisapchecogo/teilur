output "ecr_repository_url" {
  description = "ECR repository URL"
  value       = aws_ecr_repository.teilur.repository_url
}

output "cognito_user_pool_id" {
  description = "Cognito User Pool ID"
  value       = aws_cognito_user_pool.teilur.id
}

output "cognito_client_id" {
  description = "Cognito App Client ID"
  value       = aws_cognito_user_pool_client.teilur.id
}

output "agentcore_runtime_id" {
  description = "AgentCore Runtime ID"
  value       = awscc_bedrockagentcore_runtime.teilur.agent_runtime_id
}

output "gateway_url" {
  description = "AgentCore Gateway URL"
  value       = awscc_bedrockagentcore_gateway.teilur.gateway_url
}
