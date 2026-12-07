# Side Projects

## Reference templates (public)

Small, self-contained templates I published as references for common infrastructure work. They are built with AI coding assistants and validated in CI (lint, validate, config checks). They have not been run against a live production environment.

<div class="grid cards" markdown>

- **[docker-cicd-template](https://github.com/janantowatori/docker-cicd-template)**

    CI/CD for a Dockerized service on GitHub Actions and GitLab CI: test, build, SSH deploy with health check and automatic rollback.

- **[ansible-linux-hardening](https://github.com/janantowatori/ansible-linux-hardening)**

    Ansible role for a Debian/Ubuntu security baseline: SSH, firewall, fail2ban, automatic updates and sysctl.

- **[terraform-google-web-server](https://github.com/janantowatori/terraform-google-web-server)**

    Terraform module for a hardened web server on Google Cloud: custom VPC, least-privilege service account, Shielded VM, IAP SSH.

- **[monitoring-stack-compose](https://github.com/janantowatori/monitoring-stack-compose)**

    Prometheus, Grafana and Alertmanager with node and container metrics, provisioned as code, with a GCE discovery example.

</div>

## Personal projects

Built outside work. Source code is not public yet.

<div class="grid cards" markdown>

- **Crypto paper-trading bot**

    LLM-assisted bot with a risk engine. A fast model screens, a stronger model decides. Testnet only, no real money, with extensive automated tests.

- **Crypto signal research**

    Backtests and forward tests, including a survivorship-bias check that invalidated a promising strategy. Honest "no edge found" results are documented.

- **Homelab**

    Self-hosted photo and file server, a password manager behind Tailscale, network-wide ad blocking and a host observability dashboard, run with Docker Compose.

- **PDF Studio**

    Browser-only PDF combiner and editor. Files never leave the device.

- **Stock screener**

    Screens IDX and US markets, with screening rules configured in YAML.

</div>
