output "public_ip" {
  value = try(aws_instance.lab[0].public_ip, null)
}
