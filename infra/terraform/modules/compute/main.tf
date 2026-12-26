resource "aws_security_group" "instance" {
  name        = "${var.name}-instance-sg"
  description = "Outbound access for the optional SSM-managed lab EC2 instance"
  vpc_id      = var.vpc_id

egress {
  description = "Allow HTTPS to approved outbound destinations"
  from_port   = 443
  to_port     = 443
  protocol    = "tcp"

  cidr_blocks = var.allowed_egress_cidrs
}
  tags = {
    Name = "${var.name}-instance-sg"
  }
}

data "aws_ami" "amazon_linux" {
  most_recent = true
  owners      = ["amazon"]

  filter {
    name   = "name"
    values = ["al2023-ami-*-x86_64"]
  }

  filter {
    name   = "virtualization-type"
    values = ["hvm"]
  }
}

resource "aws_instance" "lab" {
  count                       = var.create_ec2 ? 1 : 0
  ami                         = data.aws_ami.amazon_linux.id
  instance_type               = "t3.micro"
  subnet_id                   = var.subnet_id
  vpc_security_group_ids      = [aws_security_group.instance.id]
  iam_instance_profile        = aws_iam_instance_profile.instance[0].name
  associate_public_ip_address = true
  user_data_replace_on_change = true
  depends_on                  = [aws_iam_role_policy_attachment.ecr_read_only, aws_iam_role_policy_attachment.ssm_core]

  metadata_options {
    http_tokens = "required"
  }

  user_data = <<-USERDATA
    #!/bin/bash
    dnf install -y docker
    systemctl enable --now docker
    systemctl enable --now amazon-ssm-agent || true
    usermod -aG docker ec2-user
  USERDATA

  root_block_device {
    volume_type           = "gp3"
    volume_size           = 8
    encrypted             = true
    delete_on_termination = true
  }

  tags = {
    Name = "${var.name}-ec2"
  }
}
