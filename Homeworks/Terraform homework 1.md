# Домашняя работа: развёртывание Nginx и WordPress с помощью Terraform и Docker-провайдера
## 1. Цель работы
С помощью Terraform и провайдера `kreuzwerker/docker` развернуть локально (на виртуальной машине) два контейнера:
- **Nginx** — как reverse-proxy / веб-сервер;
- **WordPress** — как веб-приложение.
Также в работе демонстрируются:
- работа с переменными Terraform (типы `string`, `number`, `bool`, `list`, `map`, `object`);
- генерация случайного значения (`random_password`);
- создание локального файла (`local_file`);
- чтение локального файла через `data`-источник (`local_file`);
- передача параметров контейнеров через переменные и интерполяцию строк.
---
## 2. Структура проекта
```text
terraform-cloud/
├── provider.tf      # настройка Terraform и Docker-провайдера
├── main.tf          # образы, контейнеры, вспомогательные ресурсы
├── variables.tf     # объявление переменных
├── .gitignore       # исключения для Git
└── (генерируемые файлы: terraform.tfstate, .terraform/, /tmp/xxx.txt)
```

> [!info] Как Terraform читает файлы  
> Terraform читает **все `*.tf` файлы в каталоге** как единую конфигурацию. Разбиение на файлы — соглашение для удобства чтения и командной работы, а не требование языка.


## 3. Файл `provider.tf`

```hcl

terraform {
  required_version = ">=1.8.2"
  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "~> 3.6"
    }
  }
}
provider "docker" {
  host = "unix:///var/run/docker.sock"
}
```
### Что здесь происходит

- **`terraform { required_version = ">=1.8.2" }`** — минимальная версия Terraform, с которой работает конфигурация.
- **`required_providers`** — декларация, что для ресурсов типа `docker_*` нужен провайдер `kreuzwerker/docker` версии `~> 3.6`. Terraform скачает его бинарник при `terraform init` в каталог `.terraform/providers/`.
- **`provider "docker" { host = ... }`** — настройка подключения. Docker-провайдер будет общаться с локальным Docker Daemon через **Unix-сокет** `/var/run/docker.sock`.
    

### Важно: где находится сам плагин

> [!note]  
> В `provider.tf` лежит **декларация** «я хочу использовать провайдер docker с такими настройками». Сам **исполняемый плагин** скачивается при `terraform init` в `.terraform/providers/`. Это отдельный процесс, который Terraform запускает и с которым общается по протоколу Terraform Plugin Protocol (gRPC).

### Цепочка взаимодействия

text

Terraform CLI
   │  (gRPC, Terraform Plugin Protocol)
   ▼
Плагин провайдера kreuzwerker/docker   ← отдельный процесс
   │  (HTTP/REST, Docker Engine API)
   ▼
/var/run/docker.sock                  ← Unix-сокет
   │
   ▼
Docker Daemon (на той же ВМ)
   │
   ▼
Контейнеры nginx и wordpress

Terraform сам напрямую в сокет не ходит — он делегирует это плагину. Плагин знает схему ресурсов `docker_image` и `docker_container` и переводит декларации HCL в HTTP-запросы к Docker Engine API.

---

## 4. Файл `variables.tf`

Здесь объявлены переменные разных типов — это демонстрация типизации и параметризации конфигурации.

```
```hcl

variable "string" {
  type    = string
  default = "some string"
}
variable "number" {
  type    = number
  default = 1
}
variable "list_of_strings" {
  type    = list(string)
  default = ["a", "b", "c"]
}
variable "list_of_numbers" {
  type    = list(number)
  default = [1, 2, 3]
}
variable "bool" {
  type    = bool
  default = true
}
variable "map" {
  type = map(string)
  default = {
    name       = "John"
    surname    = "Connor"
    try_number = 10
  }
}
```
### Основная переменная `containers`

```
variable "containers" {
  type = map(object({
    name  = string
    image = string
    ports = object({
      external = number
      internal = number
    })
  }))
  default = {
    nginx = {
      name  = "reverse-proxy-nginx"
      image = "nginx:1.21.1"
      ports = {
        internal = 80
        external = 1080
      }
    },
    wordpress = {
      name  = "web-wordpress"
      image = "wordpress:latest"
      ports = {
        internal = 80
        external = 2080
      }
    }
  }
}
```
Это `map(object(...))` — словарь, где ключи (`nginx`, `wordpress`) задают имена экземпляров, а значения — объекты с полями `name`, `image`, `ports`. Благодаря этому в `main.tf` можно обращаться к параметрам через `var.containers.nginx.image`, `var.containers.nginx.ports.external` и т.д.

> [!tip] Смысл параметризации  
> Чтобы поменять образ, имя контейнера или порт — достаточно изменить значение в одном месте (`variables.tf` или `terraform.tfvars`), а не искать по всему `main.tf`.

---
## 5. Файл `main.tf`

### 5.1. Образы

```hcl

resource "docker_image" "nginx" {
  name         = var.containers.nginx.image
  keep_locally = true
}
resource "docker_image" "wordpress" {
  name         = var.containers.wordpress.image
  keep_locally = true
}
```

- **`docker_image`** — тип ресурса провайдера `kreuzwerker/docker`, означает «образ Docker».
    
- **`"nginx"` и `"wordpress"`** — локальные имена ресурсов внутри конфигурации (произвольные, нужны для ссылок вида `docker_image.nginx.image_id`).
    
- **`name`** — имя образа с тегом (`nginx:1.21.1`, `wordpress:latest`).
    
- **`keep_locally = true`** — при `terraform destroy` образ не будет удалён из локального Docker (останется на диске).
    

Провайдер при создании ресурса обращается к Docker Daemon: проверяет наличие образа, при необходимости скачивает его (`docker pull`), а затем возвращает атрибут **`image_id`** — SHA256-идентификатор образа.

### 5.2. Контейнеры
```
resource "docker_container" "nginx" {
  image = docker_image.nginx.image_id
  name  = "our-cool-project-${var.containers.nginx.name}"
  ports {
    internal = var.containers.nginx.ports.internal
    external = var.containers.nginx.ports.external
  }
  network_mode = "bridge"
}
resource "docker_container" "wordpress" {
  image = docker_image.wordpress.image_id
  name  = "our-cool-project-${var.containers.wordpress.name}"
  ports {
    internal = var.containers.wordpress.ports.internal
    external = var.containers.wordpress.ports.external
  }
  network_mode = "bridge"
}
```
- **`image = docker_image.nginx.image_id`** — ссылка на атрибут ранее созданного ресурса `docker_image.nginx`. Это создаёт **неявную зависимость**: контейнер не будет создан, пока образ не будет готов.
    
- **`name = "our-cool-project-${var.containers.nginx.name}"`** — интерполяция строки. При значениях из переменных получаются имена:
    
    - `our-cool-project-reverse-proxy-nginx`
        
    - `our-cool-project-web-wordpress`
        
- **`ports { internal / external }`** — проброс портов: `external` на хосте → `internal` внутри контейнера.
    
    - Nginx: хост `1080` → контейнер `80`.
        
    - WordPress: хост `2080` → контейнер `80`.
        
- **`network_mode = "bridge"`** — контейнеры подключаются к стандартной bridge-сети Docker.
    

---

## 7. Сеть внутри контейнеров и взаимодействие по IP

### 7.1. Как устроена сеть Docker по умолчанию

Когда контейнер запускается с `network_mode = "bridge"`, он подключается к **стандартной bridge-сети Docker** (обычно называется `bridge`). Это виртуальный коммутатор на хосте.

На хосте (вашей виртуальной машине) создаётся интерфейс **`docker0`** — это bridge-интерфейс, через который контейнеры общаются с хостом и друг с другом.

Каждому контейнеру в bridge-сети назначается:

- **внутренний IP** из подсети bridge-сети (обычно `172.17.0.0/16`);
- **свой сетевой интерфейс** внутри контейнера (обычно `eth0`);
- **свой loopback** (`lo`, `127.0.0.1`).

### 7.2. Схема сети

```
```text

Хост (виртуальная машина)
├── eth0 (внешний интерфейс ВМ, например 10.0.1.x)
├── lo   (127.0.0.1)
└── docker0 (bridge, например 172.17.0.1/16)
        │
        ├── vethXXXX ──► контейнер nginx
        │                 ├── eth0: 172.17.0.2
        │                 └── lo:   127.0.0.1
        │
        └── vethYYYY ──► контейнер wordpress
                          ├── eth0: 172.17.0.3
                          └── lo:   127.0.0.1
```
- **`docker0`** — виртуальный мост на хосте, его IP обычно `172.17.0.1`.
    
- **`vethXXXX` / `vethYYYY`** — виртуальные Ethernet-пары: один конец в хосте (в bridge), другой — внутри контейнера как `eth0`.
    
- Контейнеры видят друг друга по внутренним IP (например, `172.17.0.2` и `172.17.0.3`), если находятся в одной bridge-сети.
    
- Контейнеры видят хост по IP bridge-интерфейса (`172.17.0.1`).
    

### 7.3. Как работает проброс портов (`ports`)

В `main.tf` задано:
```
```hcl

ports {
  internal = 80
  external = 1080
}
```
Это означает: **порт 1080 на хосте** перенаправляется на **порт 80 внутри контейнера**.
Docker реализует это через **iptables** (NAT-правила):
- входящий трафик на `хост:1080` → DNAT → `контейнер:80`;
- ответный трафик проходит обратно.
Аналогично для WordPress: `хост:2080` → `контейнер:80`.
### 7.4. Как вы взаимодействуете с сервисами

**С самой виртуальной машины (localhost):**

|Сервис|Адрес|
|---|---|
|Nginx|`http://127.0.0.1:1080` или `http://localhost:1080`|
|WordPress|`http://127.0.0.1:2080` или `http://localhost:2080`|

**С другой машины в сети (если порты доступны по IP ВМ):**

|Сервис|Адрес|
|---|---|
|Nginx|`http://<IP_ВМ>:1080`|
|WordPress|`http://<IP_ВМ>:2080`|

**Изнутри контейнера:**

- Nginx слушает `0.0.0.0:80` внутри своего network namespace.
- WordPress слушает `0.0.0.0:80` внутри своего network namespace.
- Изнутри контейнера nginx можно обратиться к WordPress по его внутреннему IP (`172.17.0.3:80`), если они в одной bridge-сети и правила безопасности/фаервол не мешают.

### 7.5. Какие интерфейсы и порты вы увидите

**На хосте (ВМ):**

ip addr
eth0 — внешний интерфейс ВМ
lo   — 127.0.0.1
docker0 — 172.17.0.1/16 (bridge)
ss -tulpn | grep -E '1080|2080'
LISTEN 0 4096 0.0.0.0:1080  ...  (docker-proxy для nginx)
LISTEN 0 4096 0.0.0.0:2080  ...  (docker-proxy для wordpress)

**Внутри контейнера nginx:**

docker exec -it our-cool-project-reverse-proxy-nginx ip addr
eth0: 172.17.0.2/16
lo:   127.0.0.1/8
docker exec -it our-cool-project-reverse-proxy-nginx ss -tulpn
LISTEN 0 511 0.0.0.0:80  (nginx)

**Внутри контейнера wordpress:**

docker exec -it our-cool-project-web-wordpress ip addr
eth0: 172.17.0.3/16
lo:   127.0.0.1/8
docker exec -it our-cool-project-web-wordpress ss -tulpn
LISTEN 0 511 0.0.0.0:80  (apache/php)

### 7.6. Как проверить связь

1. **С хоста на контейнер по проброшенному порту:**
    curl http://127.0.0.1:1080
    curl http://127.0.0.1:2080
    
2. **С хоста на контейнер по внутреннему IP:**
    curl http://172.17.0.2:80
    curl http://172.17.0.3:80
    
3. **Из контейнера nginx в контейнер wordpress:**
    docker exec -it our-cool-project-reverse-proxy-nginx curl http://172.17.0.3:80
4. **Проверить, какие порты слушаются на хосте:**
    ss -tulpn
5. **Посмотреть сети Docker:**
    docker network ls
    docker network inspect bridge
### 7.7. Итоговая схема взаимодействия

Ваш браузер / curl
   │
   │ http://<IP_ВМ>:1080  (или 127.0.0.1:1080)
   ▼
Хост: порт 1080 (docker-proxy / iptables DNAT)
   │
   ▼
Контейнер nginx: порт 80 (внутри bridge-сети, IP 172.17.0.2)
   │
   │ (при необходимости) http://172.17.0.3:80
   ▼
Контейнер wordpress: порт 80 (IP 172.17.0.3)

Cхема работы сети:
Извне:  Клиент → IP_ВМ:1080 → DNAT → docker0 → veth → eth0 контейнера → nginx:80
Изнутри: nginx → eth0 → veth → docker0 → veth → eth0 wordpress → wordpress:80
В интернет: wordpress → eth0 → veth → docker0 → SNAT (MASQUERADE на хосте) → eth0 хоста → интернет
На хост:  nginx → eth0 → veth → docker0 → 172.17.0.1 (хост)

---

## 8. Итог

- ☑Настроен Terraform с Docker-провайдером (`kreuzwerker/docker`), подключение к локальному Docker Daemon через Unix-сокет `/var/run/docker.sock`.
    
- ☑Описаны переменные разных типов, включая `map(object(...))` для параметров контейнеров.
    
- ☑Созданы образы `nginx:1.21.1` и `wordpress:latest` (`docker_image`).
    
- ☑Созданы контейнеры с пробросом портов (`1080→80`, `2080→80`) и `network_mode = "bridge"`.
    
- ☑Разобрана цепочка «Terraform → плагин провайдера → Unix-сокет → Docker Daemon → контейнеры».
    
- ☑Объяснена сеть: bridge-сеть Docker, интерфейс `docker0`, внутренние IP контейнеров, проброс портов через iptables, доступ по `localhost` и по IP ВМ.