module "network" {
  source = "./modules/network"

  name               = var.project_name
  vpc_cidr           = var.vpc_cidr
  public_subnet_cidr = var.public_subnet_cidr
  availability_zone  = var.availability_zone != "" ? var.availability_zone : data.aws_availability_zones.available.names[0]
}

module "compute" {
  source = "./modules/compute"

  name       = var.project_name
  vpc_id     = module.network.vpc_id
  subnet_id  = module.network.public_subnet_id
  create_ec2 = var.create_ec2
}

resource "aws_ecr_repository" "app" {
  name                 = "${var.project_name}/task-tracker-api"
  image_tag_mutability = "IMMUTABLE"
  force_delete         = true

  image_scanning_configuration {
    scan_on_push = true
  }

  encryption_configuration {
    encryption_type = "AES256"
  }

  tags = {
    Project     = var.project_name
    Environment = "lab"
    ManagedBy   = "Terraform"
  }
}
