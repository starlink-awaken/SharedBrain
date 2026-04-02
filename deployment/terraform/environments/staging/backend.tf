terraform {
  backend "s3" {
    bucket = "bos-terraform-state-staging"
    key    = "eks/terraform.tfstate"
    region = "us-west-2"
  }
}
