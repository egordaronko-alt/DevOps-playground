## Архитектура Kubernetes (Control Plane, функции)
---
![Скриншот](../DevOps_Lectures/Pictures/Pasted%20image%2020261204172225.png)
![Скриншот|348](../DevOps_Lectures/Pictures/Pasted%20image%2020261204172348.png)
> [!important] 🔴 Kube-apiserver
> Центральный компонент управления, единственная точка входа для всех запросов к кластеру.
> 
> **Функции:**
> - REST API для управления ресурсами
> - Валидация и аутентификация запросов
> - Применение изменений к состоянию кластера
> - Горизонтальное масштабирование через load balancer
![Скриншот|348](../DevOps_Lectures/Pictures/Pasted%20image%2020261204172654.png)

---
> [!important] 🔴 Etcd
> Хранилище данных кластера.
> 
> **Особенности:**
> - Хранит конфигурацию, секреты, состояние объектов
> - Raft consensus алгоритм для консистентности
> - Поддержка бэкапов и восстановления
> - Рекомендуется выделенный hardware под etcd в production
### ⚙️ Etcd: Важные параметры

```bash
--listen-client-urls=https://127.0.0.1:2379
--listen-peer-urls=https://192.168.1.100:2380
--initial-cluster-state=new
--cert-file=/etc/etcd/server.crt
--key-file=/etc/etcd/server.key
```
### 💾 Backup etcd (критически важно!)
**Создание snapshot:**
bash
ETCDCTL_API=3 etcdctl snapshot save /backup/etcd-snapshot-$(date +%Y%m%d).db \
  --endpoints=https://127.0.0.1:2379 \
  --cacert=/etc/etcd/pki/ca.crt \
  --cert=/etc/etcd/pki/server.crt \
  --key=/etc/etcd/pki/server.key
**Восстановление из snapshot:**
ETCDCTL_API=3 etcdctl snapshot restore /backup/etcd-snapshot.db \
  --data-dir=/var/lib/etcd-restored

> [!danger] 🔴 ВАЖНО  
> Никогда не редактировать etcd вручную в кластере!!!
---
### Kube-controller-manager
**Роль:** Управление контроллерами, которые поддерживают желаемое состояние кластера.
**Основные контроллеры:**
1. **Deployment Controller** — управляет ReplicaSets
2. **ReplicaSet Controller** — поддерживает количество реплик
3. **Node Controller** — мониторит состояние узлов
4. **Job Controller** — запускает и завершает Jobs
5. **Endpoint Controller** — синхронизирует Endpoints с Services
6. **Namespace Controller** — удаляет ресурсы в namespace
7. **Service Account Controller** — создаёт ServiceAccounts для namespaces
### Пример работы controller:
**ReplicaSet контроллер видит:**
```yaml
apiVersion: apps/v1
kind: ReplicaSet
spec:
  replicas: 3  # Желаемое количество
```
---
### Kube-scheduler
**Роль:** Привязка неподключенных подов к узлам (binding).
#### Процесс планирования:
1. **Filtering** — отсеивание неподходящих узлов
   - Достаточно ресурсов (CPU, Memory, GPU)
   - Node selector/label match
   - Taints/tolerations
   - Node affinity
2. **Scoring** — оценка подходящих узлов
   - CPU/Memory load balancing
   - Zone spreading
   - Soft affinity rules
1. **Binding** — финальное назначение
![Скриншот|586](../DevOps_Lectures/Pictures/Pasted%20image%2020261204174403.png)
### Kube-scheduler
**Пример кастомного scheduler:**
```yaml
# Создание пода с селектором узла
apiVersion: v1
kind: Pod
metadata:
  name: nginx
spec:
  nodeSelector:
    gpu: "true"  # Только на GPU узлах
  containers:
  - name: nginx
    image: nginx
```
---
# Worker Node компоненты

## Kubelet

**Роль:** Агент, работающий на каждом Worker Node, управляет подами на узле.

**Основные функции:**
- Регистрация узла в кластере
- Получение PodSpecs от API Server
- Поддержание контейнеров в рабочем состоянии
- Мониторинг состояния подов и отчёт в Control Plane
- Выполнение liveness и readiness probes
#### Рабочий процесс:
- **kubelet регистрирует узел**
  Node: worker-01 → API Server
- **Получает список подов для запуска**
  API Server → PodSpecs → kubelet
- **Взаимодействие с Container Runtime**
  kubelet → CRI (Container Runtime Interface) → containerd / CRI-O / Docker
#### Важные файлы kubelet:
``` bash
/var/lib/kubelet/config.yaml      # Конфигурация
/var/lib/kubelet/kubeadm-flags.env
/etc/kubernetes/pki/ca.crt        # Certificates
```
---
### Kube-proxy
**Роль:** Сетевой прокси, реализующий Service и Endpoints концепцию.
**Режимы работы:**
1. **iptables** (по умолчанию) — настройка правил firewall
2. **ipvs** — использование IP Virtual Server для лучшей производительности
3. **userspace** — устаревший режим
## Как работает Service
```yaml
apiVersion: v1
kind: Service
metadata:
  name: nginx-service
spec:
  selector:
    app: nginx
  ports:
  - port: 80
    targetPort: 8080
  type: ClusterIP  # Внутренний IP
```
## Маппинг:
- **ClusterIP (10.96.123.45:80)**
    - → kube-proxy правила
        - → Endpoints (10.244.1.5:8080, 10.244.2.3:8080)
## Производительность:
**# IPVS режим (рекомендуется для крупных кластеров)**
bash
kube-proxy --proxy-mode=ipvs

---
### CoreDNS
**Роль:** DNS сервер для кластера, обеспечивает разрешение имён Services и Pods.
**Основные функции:**
- Разрешение имён Services внутри кластера
- DNS для подов (pod-name.namespace.pod.cluster.local)
- Автоматическое обнаружение новых Services и Endpoints
- Интеграция с Service Discovery
#### Как работает DNS:
**Service DNS**
```
nginx-service.default.svc.cluster.local
```
---
#### Container Runtime Interface (CRI)
**Поддерживаемые runtime:**
- **containerd** (рекомендуется) — стандарт от CNCF
- **CRI-O** — легковесная альтернатива
- **Docker Engine** — поддержка прекращена в 1.24+
**Проверка runtime:**
```bash
kubectl get nodes -o wide
```
---
# Сетевые плагины CNI (сетевые драйверы)
Без них поды не смогут общаться
### 1. Calico
**Особенности:**
- Политики сетевой безопасности (NetworkPolicy)
- BGP роутинг для маршрутизации
- Поддержка eBPF mode для производительности
- Подходит для облачных и bare-metal
**Установка:**
```bash
kubectl apply -f https://docs.projectcalico.org/manifests/calico.yaml
```
### Пример NetworkPolicy:
```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: deny-all
spec:
  podSelector: {}
  policyTypes:
  - Ingress
  - Egress
```
### 2. Weave Net
**Особенности:**
- Простой в установке
- Автоматическое обнаружение топологии
- Встроенное шифрование трафика (опционально)
- DNS для пода с автоматическими DNS именами
**Установка:**
```bash
kubectl apply -f "https://cloud.weave.works/k8s/net?k8s-version=$(kubectl version | base64 | tr -d '\n')"
```
### 2. Flannel
### 3. Cilium

![Скриншот|599](../DevOps_Lectures/Pictures/Pasted%20image%2020261205161112.png)

---
# Helm 3

Helm - пакетный менеджер для Kubernetes (как apt и yum)
Превращает сложный YAML файл в простые команды
![Скриншот|465](../DevOps_Lectures/Pictures/Pasted%20image%2020261207211149.png)
# Helm
## Концепции
- **Chart** — пакет, содержащий все необходимые ресурсы для приложения
- **Release** — экземпляр Chart, развёрнутый в кластере
- **Repository** — место хранения Charts
- **Values** — параметры конфигурации для Chart
## Преимущества
- Шаблонизация YAML манифестов
- Версионирование конфигураций
- Rollback к предыдущим версиям
- Управление зависимостями

# Базовые команды Helm
## Работа с репозиториями
### Добавление репозитория
*Добавляет сторонний репозиторий (склад чартов) в локальный конфиг Helm.*
```bash
helm repo add bitnami https://charts.bitnami.com/bitnami
helm repo add jetstack https://charts.jetstack.io
```
### Обновление списка чартов

_Синхронизирует локальный кэш с удаленными репозиториями, чтобы вы видели актуальные версии._
```
helm repo update
```
### Поиск чартов
_Ищет конкретный чарт (например, nginx или postgresql) в подключенных репозиториях._
```
helm search repo nginx
helm search repo postgresql
```
### Список репозиториев
_Показывает все репозитории, которые вы уже добавили._
```
helm repo list
```
![Скриншот|354](../DevOps_Lectures/Pictures/Pasted%20image%2020261208205641.png)
![Скриншот|383](../DevOps_Lectures/Pictures/Pasted%20image%2020261208205702.png)
![Скриншот|509](../DevOps_Lectures/Pictures/Pasted%20image%2020261208205721.png)
![Скриншот|423](../DevOps_Lectures/Pictures/Pasted%20image%2020261208205739.png)
![Скриншот|484](../DevOps_Lectures/Pictures/Pasted%20image%2020261208205803.png)

---
# Диагностика ошибок в Helm
### Подробный вывод при установке
*Запускает установку в режиме симуляции (`--dry-run`) с выводом отладочной информации (`--debug`), не создавая ресурсы в кластере.*
```bash
helm install my-app ./my-chart --debug --dry-run
```
### Просмотр сгенерированных манифестов
_Выводит итоговые YAML-манифесты, которые будут применены в кластере, без их фактической установки._

```
helm template ./my-chart
```
### Проверка синтаксиса чарта
_Проверяет чарт на наличие синтаксических ошибок и проблем с шаблонами._
```
helm lint ./my-chart
```
### Проверка версий
_Показывает текущие версии Helm и kubectl, чтобы убедиться в их совместимости._
```
helm version
kubectl version
```
commited