module "bos_staging" {
  source = "../../modules/eks"
  
  cluster_name = "bos-staging"
  environment  = "staging"
  
  # 小规模配置用于测试
  node_groups = {
    general = {
      desired_size = 2
      instance_types = ["t3.medium"]
    }
  }
}
