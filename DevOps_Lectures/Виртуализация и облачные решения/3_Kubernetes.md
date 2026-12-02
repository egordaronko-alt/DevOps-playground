Kubernetes - платформа для оркестрации контейнеров.
![[Pasted image 20261129221218.png|513]]
![[Pasted image 20261129221244.png|634]]![[Pasted image 20261129221523.png|243]]![[Pasted image 20261129221557.png|367]]
![[Pasted image 20261130120952.png|475]]
[[POD]] - выступает оберткой для группировки контейнеров которые связаны друг с другом (для проксирования, сбора логов)

---
![[Pasted image 20261130121900.png|439]]
[[ReplicaSet]] - смотритель над количеством подов (если создать ReplicaSet с 3 подами, а затем в ручную удалим под, то kubernetes автоматически создаст новый под) это и есть Selfhealthing (самовосстановление). На практике Replicaset никогда не используется напрямую, вместо этого используется Deployment, который создает ReplicaSet автоматически.

---
![[Pasted image 20261130122712.png|540]]
В отличии от Deployment Job запускается и завершается(создает Pod и переходит в состояние complited)

---
![[Pasted image 20261130122851.png|477]]
[[CronJob]] - аналог Cron в linux, формат расписания тот же.

---
![[Pasted image 20261130122930.png|461]]
[[Deployment]] - самый важный примитив. 96%
Ключевая фишка Rolling update - при изменении версии образа Kubernetes создает новый ReplicaSet и постепенно переключает трафик на новый ReplicaSet.

---
![[Pasted image 20261130123113.png|511]]
Используется, когда нужен Pod на каждом Node в кластере.

---
![[Pasted image 20261130123415.png|509]]
Podы имеют стабильные имена, нужен для баз данных например.

---
![[Pasted image 20261130123554.png|456]]

---

Ubuntu VM       → ядро + systemd + apt + все пакеты + shell          ≈ 3–5 ГБ   (полная ОС)
Нода                 → та же Ubuntu VM, но + container runtime + kubelet   ≈ 3–5 ГБ   (машина, где живут поды)
Контейнер       → библиотеки + конфиги + приложение, БЕЗ ядра         ≈ 110 МБ   (урезанный userland)
Процесс на хосте → вообще ничего своего

---
![[Pasted image 20261201172549.png|568]]

---
![[Pasted image 20261201172642.png|567]]

---
![[Pasted image 20261201172840.png|550]]

---
# Локальные кластеры (kind, k3s, k3d, minicube)

kind - Запускает Kubernetes кластер в Docker контейнерах
Преимущества:
- Быстрый старт (<1 минуты)
- Минимальное потребление ресурсов
- Поддержка мультинодовых кластеров
- Идеально для тестирования
### **Установка**
#### Linux
>curl -Lo ./kind https://kind.sigs.k8s.io/dl/v0.20.0/kind-linux-amd64
   chmod +x ./kind
   sudo mv ./kind /usr/local/bin/kind
### Запуск кластера

>kind create cluster --name my-cluster
### **Проверка**

>kubectl cluster-info --context kind-my-cluster
   kubectl get nodes

### **Мультинодовый кластер (конфигурация):**
\# kind-config.yaml
\#kind: Cluster
apiVersion: kind.x-k8s.io/v1alpha4
nodes:
  \- role: control-plane
  \- role: worker
  \- role: worker

kind create cluster --config kind-config.yaml - команда создания кластера
# k3s (lightweight kubernetes)
Облегченный Kubernetes от Rancher. Один бинарный файл. Для edge и IoT.
Преимущества:
- Полнофункциональный Kubernetes
- Малое потребление ресурсов (512MB RAM)
- Встроенный LoadBalancer и Storage
- Готов к продакшену
## **Установка**
>curl -sfL https://get.k3s.io | sh -
## **Проверка**
>sudo k3s kubectl get nodes
## **Использование обычного kubectl**
\# Скопировать конфиг
mkdir ~/.kube
sudo cp /etc/rancher/k3s/k3s.yaml ~/.kube/config
sudo chown $USER ~/.kube/config
\# Теперь работает обычный kubectl
kubectl get nodes

![[Pasted image 20261201205345.png|541]]

---
![[Pasted image 20261202091449.png|459]]
![[Pasted image 20261202091927.png|420]]![[Pasted image 20261202091941.png|484]]![[Pasted image 20261202091954.png|432]]