module "bos_production" {
  source = "../../modules/eks"
  
  cluster_name = "bos-production"
  environment  = "production"
  
  # 生产配置
  node_groups = {
    general = {
      desired_size = 5
      instance_types = ["m6i.xlarge"]
    }
    
    spot = {
      desired_size = 10
      instance_types = ["m6i.large", "m5.large", "m5a.large"]
    }
  }
}
