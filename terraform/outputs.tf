output "public_ip" {
  description = "Public IP of the AIMS portal server"
  value       = aws_eip.web.public_ip
}

output "portal_url" {
  description = "Open this once the instance finishes booting (~2 min)"
  value       = "http://${aws_eip.web.public_ip}"
}

output "ssh_command" {
  description = "SSH into the instance (requires key_name to be set)"
  value       = var.key_name != "" ? "ssh ubuntu@${aws_eip.web.public_ip}" : "set key_name to enable SSH"
}
