## Архитектура Kubernetes (Control Plane, функции)
---
![[Pasted image 20261204172225.png]]
![[Pasted image 20261204172348.png|348]]
> [!important] 🔴 Kube-apiserver
> Центральный компонент управления, единственная точка входа для всех запросов к кластеру.
> 
> **Функции:**
> - REST API для управления ресурсами
> - Валидация и аутентификация запросов
> - Применение изменений к состоянию кластера
> - Горизонтальное масштабирование через load balancer
![[Pasted image 20261204172654.png|348]]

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
![[Pasted image 20261204174403.png|586]]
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
## Worker Node компоненты

### Kubelet

**Роль:** Агент, работающий на каждом Worker Node, управляет подами на узле.

**Основные функции:**
- Регистрация узла в кластере
- Получение PodSpecs от API Server
- Поддержание контейнеров в рабочем состоянии
- Мониторинг состояния подов и отчёт в Control Plane
- Выполнение liveness и readiness probes