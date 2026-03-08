resource "awscc_bedrockagentcore_gateway" "teilur" {
  name            = var.project_name
  description     = "Teilur financial AI agent gateway"
  protocol_type   = "MCP"
  authorizer_type = "NONE"
  role_arn        = aws_iam_role.agentcore_execution.arn
}

resource "awscc_bedrockagentcore_runtime" "teilur" {
  agent_runtime_name = var.project_name
  description        = "Teilur financial AI agent runtime"

  agent_runtime_artifact = {
    container_configuration = {
      container_uri = "${aws_ecr_repository.teilur.repository_url}:${var.image_tag}"
    }
  }

  network_configuration = {
    network_mode = "PUBLIC"
  }

  role_arn = aws_iam_role.agentcore_execution.arn

  environment_variables = {
    AWS_REGION                 = var.aws_region
    COGNITO_USER_POOL_ID       = aws_cognito_user_pool.teilur.id
    COGNITO_APP_CLIENT_ID      = aws_cognito_user_pool_client.teilur.id
    BEDROCK_MODEL_ID           = "us.anthropic.claude-sonnet-4-20250514-v1:0"
    BEDROCK_EMBEDDING_MODEL_ID = "amazon.titan-embed-text-v2:0"
    LANGFUSE_PUBLIC_KEY        = var.langfuse_public_key
    LANGFUSE_SECRET_KEY        = var.langfuse_secret_key
    LANGFUSE_HOST              = var.langfuse_host
  }
}
