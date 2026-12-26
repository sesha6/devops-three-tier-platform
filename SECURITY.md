# Security policy

This is a learning repository, not a production-certified application.

- Never commit credentials, access keys, real database passwords, kubeconfig files or Terraform state.
- The credentials in Compose and the instructions are local-lab examples only.
- Restrict SSH to a trusted single IP if you enable the optional EC2 instance.
- Review Terraform plans and AWS charges before applying.
- For real deployments, use a managed secrets solution, least-privilege IAM, private networking, image provenance/signing, network policies, backups and a tested recovery process.

For a learning issue, open a GitHub issue without including secrets or sensitive infrastructure details.
