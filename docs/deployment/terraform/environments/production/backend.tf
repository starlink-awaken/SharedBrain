terraform {
  backend "s3" {
    bucket = "bos-terraform-state-production"
    key    = "eks/terraform.tfstate"
    region = "us-west-2"
  }
}
