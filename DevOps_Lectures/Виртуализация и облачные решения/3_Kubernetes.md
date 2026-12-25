Kubernetes - платформа для оркестрации контейнеров.
![Скриншот|513](../DevOps_Lectures/Pictures/Pasted%20image%2020261129221218.png)
![Скриншот|634](../DevOps_Lectures/Pictures/Pasted%20image%2020261129221244.png)![Скриншот|243](../DevOps_Lectures/Pictures/Pasted%20image%2020261129221523.png)![Скриншот|367](../DevOps_Lectures/Pictures/Pasted%20image%2020261129221557.png)
![Скриншот|475](../DevOps_Lectures/Pictures/Pasted%20image%2020261130120952.png)
[[POD]] - выступает оберткой для группировки контейнеров которые связаны друг с другом (для проксирования, сбора логов)

---
![Скриншот|439](../DevOps_Lectures/Pictures/Pasted%20image%2020261130121900.png)
[[ReplicaSet]] - смотритель над количеством подов (если создать ReplicaSet с 3 подами, а затем в ручную удалим под, то kubernetes автоматически создаст новый под) это и есть Selfhealthing (самовосстановление). На практике Replicaset никогда не используется напрямую, вместо этого используется Deployment, который создает ReplicaSet автоматически.

---
![Скриншот|540](../DevOps_Lectures/Pictures/Pasted%20image%2020261130122712.png)
В отличии от Deployment Job запускается и завершается(создает Pod и переходит в состояние complited)

---
![Скриншот|477](../DevOps_Lectures/Pictures/Pasted%20image%2020261130122851.png)
[[CronJob]] - аналог Cron в linux, формат расписания тот же.

---
![Скриншот|461](../DevOps_Lectures/Pictures/Pasted%20image%2020261130122930.png)
[[Deployment]] - самый важный примитив. 96%
Ключевая фишка Rolling update - при изменении версии образа Kubernetes создает новый ReplicaSet и постепенно переключает трафик на новый ReplicaSet.

---
![Скриншот|511](../DevOps_Lectures/Pictures/Pasted%20image%2020261130123113.png)
Используется, когда нужен Pod на каждом Node в кластере.

---
![Скриншот|509](../DevOps_Lectures/Pictures/Pasted%20image%2020261130123415.png)
Podы имеют стабильные имена, нужен для баз данных например.

---
![Скриншот|456](../DevOps_Lectures/Pictures/Pasted%20image%2020261130123554.png)

---

Ubuntu VM       → ядро + systemd + apt + все пакеты + shell          ≈ 3–5 ГБ   (полная ОС)
Нода                 → та же Ubuntu VM, но + container runtime + kubelet   ≈ 3–5 ГБ   (машина, где живут поды)
Контейнер       → библиотеки + конфиги + приложение, БЕЗ ядра         ≈ 110 МБ   (урезанный userland)
Процесс на хосте → вообще ничего своего

---
![Скриншот|568](../DevOps_Lectures/Pictures/Pasted%20image%2020261201172549.png)

---
![Скриншот|567](../DevOps_Lectures/Pictures/Pasted%20image%2020261201172642.png)

---
![Скриншот|550](../DevOps_Lectures/Pictures/Pasted%20image%2020261201172840.png)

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

![Скриншот|541](../DevOps_Lectures/Pictures/Pasted%20image%2020261201205345.png)

---
![Скриншот|459](../DevOps_Lectures/Pictures/Pasted%20image%2020261202091449.png)
![Скриншот|420](../DevOps_Lectures/Pictures/Pasted%20image%2020261202091927.png)![Скриншот|484](../DevOps_Lectures/Pictures/Pasted%20image%2020261202091941.png)![Скриншот|432](../DevOps_Lectures/Pictures/Pasted%20image%2020261202091954.png)