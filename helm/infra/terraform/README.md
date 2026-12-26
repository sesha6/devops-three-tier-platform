# Terraform AWS lab

This root module creates a small VPC, one public subnet, routing, an outbound-only security group and an ECR repository. If you enable the optional EC2 instance, Terraform also creates its IAM role / instance profile for ECR read access and Systems Manager. The EC2 instance is **disabled by default** (`create_ec2 = false`) so the first plan does not launch compute.

## Commands

```bash
cd infra/terraform
cp terraform.tfvars.example terraform.tfvars
# Edit terraform.tfvars. Keep create_ec2=false for the first run.
terraform init
terraform fmt -recursive
terraform validate
terraform plan
# Only after reviewing the plan and checking costs:
terraform apply
terraform output
```

To push a test image to the created ECR repository, return to the project root and run this in PowerShell:

```powershell
$ecrUri = terraform output -raw ecr_repository_url
Set-Location ../..
.\scripts\push-to-ecr.ps1 -RepositoryUri $ecrUri -Region ap-south-1 -Tag first-run
```

Use a new tag for each upload because the sample ECR repository is configured with immutable tags. To remove the AWS lab resources:

```powershell
Set-Location infra/terraform
terraform destroy
```

Authenticate with AWS using an approved local method such as AWS IAM Identity Center / SSO. Do not put access keys in `.tf`, `.tfvars`, or Git. For SSO, run `aws sso login --profile YOUR_PROFILE` and set `$env:AWS_PROFILE = "YOUR_PROFILE"` in PowerShell before `terraform plan`. The AWS identity used by the ECR push script needs `ecr:GetAuthorizationToken`, `ecr:BatchCheckLayerAvailability`, `ecr:InitiateLayerUpload`, `ecr:UploadLayerPart`, `ecr:CompleteLayerUpload` and `ecr:PutImage` permissions.

## Cost and safety notes

- The default creates VPC networking and an ECR repository; it does not create an EC2 instance, EKS cluster, NAT Gateway, or load balancer.
- Set `create_ec2 = true` only after checking the current regional price and your account's eligibility. An EC2 instance, EBS volume, public IPv4 address, and ECR image storage can incur charges.
- The optional EC2 instance has no inbound SSH rule; use AWS Systems Manager Session Manager through its instance role.
- Run `terraform destroy` after practice and verify resources in the AWS Console.
- The default Terraform state is local. `backend.s3.example.tf.example` is a reference only; configure an encrypted S3 bucket and state access controls before enabling a remote backend. With Terraform 1.10+, rename the example to `backend.tf` and run `terraform init -migrate-state` to move an existing local state.

## What to explain in an interview

`main.tf` is the root composition layer. It calls the `network` and `compute` modules and creates ECR. Module files define resources; `variables.tf` keeps environment-specific values configurable; `outputs.tf` exposes IDs and repository URLs. `terraform plan` previews changes, and `apply` makes the approved changes.
