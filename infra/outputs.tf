output "instance_id" { value = aws_instance.app.id }
output "app_url" { value = "http://${aws_instance.app.public_ip}" }
output "ecr_repository" { value = aws_ecr_repository.app.repository_url }
output "artifact_bucket" { value = aws_s3_bucket.data.id }
output "github_role_arn" { value = aws_iam_role.github.arn }
output "region" { value = var.region }
output "alert_topic_arn" { value = aws_sns_topic.alerts.arn }
