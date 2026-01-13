terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.92"
    }
  }

  required_version = ">= 1.2"
}

resource "aws_key_pair" "my_key" {
  key_name   = "terraform-key"
  public_key = "ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIF8oh+/eJRolCVjlstvahBzTSFB0Mzijw5SU7/Acvj8O cartooneiei555@hotmail.com"
}
