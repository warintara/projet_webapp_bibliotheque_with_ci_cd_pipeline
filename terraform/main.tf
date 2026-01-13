# Configure the AWS Provider
provider "aws" {
  region = "eu-west-3"
}


# create a EC2 
# etape 1  : AMI 

data "aws_ami" "ubuntu_image_aws" { # sert à SÉLECTIONNER une image existante
  most_recent      = true
  owners      = ["099720109477"] # Canonical (Ubuntu)
  filter {
    name   = "name"
    values = ["ubuntu/images/hvm-ssd/ubuntu-jammy-22.04-amd64-server-*"]
  }

  filter {
    name   = "virtualization-type"
    values = ["hvm"]
  }

  filter {
    name   = "root-device-type" # c'est quoi ssd? # désigne le type de stockage racine de l’AMI.
    values = ["ebs"]  # désigne SSD # disque persistant (SSD)
  }
}
# etape 2 : create instance 
# Création de l’EC2 : definir la puissance 
resource "aws_instance" "web_server" {
  ami           = data.aws_ami.ubuntu_image_aws.id
  instance_type = "t3.micro"
  key_name      = aws_key_pair.my_key.key_name

  vpc_security_group_ids = [
    aws_security_group.allow_ssh_http.id
  ]

  tags = {
    Name = "web-server-terraform"
  }
}


# etape 3 : security group 
# Security Group = pare-feu de l’EC2
resource "aws_security_group" "allow_ssh_http" {
  name        = "allow_ssh_http"
  description = "Allow SSH and HTTP access"

  # Autoriser SSH
  ingress {
    description = "SSH"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  # Autoriser HTTP
  ingress {
    description = "HTTP"
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  # Autoriser tout le trafic sortant
  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name = "allow_ssh_http"
  }
}


# create a S3 
# Create a VPC
#resource "aws_vpc" "example" {
#  cidr_block = "10.0.0.0/16"
#}
