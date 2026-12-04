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