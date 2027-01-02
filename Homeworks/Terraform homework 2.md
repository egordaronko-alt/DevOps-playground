### **Практическое задание с самопроверкой «Подъем инфраструктуры в облаке»**

**Оформление домашнего задания**

1. Домашнее задание выполните в Google или Яндекс документе и отправьте ссылку на ваш документ в личном кабинете.
2. В названии файла укажите номер лекции и фамилию студента. Пример названия: 7.3. Подъём инфраструктуры в Yandex Cloud — Александр Александров.
3. Если нужно прикрепить дополнительные ссылки, добавьте их в свой Google или Яндекс документ.

Вы можете прислать решение в виде ссылки на ваш репозиторий в GitHub, для этого воспользуйтесь [шаблоном для домашнего задания](https://gitverse.ru/netology/sys-pattern-homework).

**Важно**

Перед началом работы над заданием изучите [Инструкция по экономии облачных ресурсов](https://gitverse.ru/netology/devops-materials/content/master/cloudwork.MD).
 

### **Задание 1**

Повторить демонстрацию лекции (развернуть vpc, 2 веб сервера, бастион сервер).
![Скриншот](../DevOps_lectures/Pictures/Pasted%20image%2020261222163051.png)
![Скриншот](../DevOps_Lectures/Pictures/Pasted%20image%2020261222163153.png)
![Скриншот](../DevOps_Lectures/Pictures/Pasted%20image%2020261222163403.png)
![Скриншот](../DevOps_Lectures/Pictures/Pasted%20image%2020261222163415.png)
![Скриншот|531](../DevOps_Lectures/Pictures/Pasted%20image%2020261222163513.png)

### **Задание 2**

1. С помощью ansible подключиться к web-a и web-b , установить на них nginx.(написать нужный ansible playbook)
![Скриншот](../DevOps_Lectures/Pictures/Pasted%20image%2020261222172218.png)
![Скриншот](../DevOps_Lectures/Pictures/Pasted%20image%2020261222172144.png)

2. Провести тестирование и приложить скриншоты развернутых в облаке ВМ, успешно отработавшего ansible playbook.  
![Скриншот](../DevOps_Lectures/Pictures/Pasted%20image%2020261222173103.png)
#### __Дополнительные задания_ (со звёздочкой)_*

Можете решить эти задания, если хотите глубже и/или шире разобраться в материале.

### **Задание 3***

Выполните действия, приложите скриншот скриптов, скриншот выполненного проекта.

1. Добавить еще одну виртуальную машину.
```yml
resource "yandex_compute_instance" "database" {
  name        = "database"
  hostname    = "database" 
  platform_id = "standard-v3"
  zone        = "ru-central1-d"


  resources {
    cores         = 2
    memory        = 1
    core_fraction = 20
  }

  boot_disk {
    initialize_params {
      image_id = data.yandex_compute_image.ubuntu_2204_lts.image_id
      type     = "network-hdd"
      size     = 10
    }
  }

  metadata = {
    user-data          = file("./cloud-init.yml")
    serial-port-enable = 1
  }

  scheduling_policy { preemptible = true }
    network_interface {
    subnet_id          = yandex_vpc_subnet.develop_d.id
    nat                = false
    security_group_ids = [yandex_vpc_security_group.LAN.id]
  }
```
![Скриншот](../DevOps_Lectures/Pictures/Pasted%20image%2020261222203057.png)
1. Установить на нее любую базу данных.
![Скриншот](../DevOps_Lectures/Pictures/Pasted%20image%2020261222203711.png)
2. Выполнить проверку состояния запущенных служб через Ansible.

### **Задание 4***

Изучите [инструкцию](https://cloud.yandex.ru/docs/tutorials/infrastructure-management/terraform-quickstart) yandex для terraform. Добейтесь работы пайплайна с безопасной передачей токена от облака в terraform через переменные окружения.

Для этого:

1. Настройте профиль для yc tools по инструкции.
2. Удалите из кода строчку “token = var.yandex_cloud_token”. Terraform будет считывать значение ENV переменной YC_TOKEN.
3. Выполните команду export YC_TOKEN=$(yc iam create-token) и в том же shell запустите terraform.
4. Для того чтобы вам не нужно было каждый раз выполнять export - добавьте данную команду в самый конец файла ~/.bashrc
![Скриншот](../DevOps_Lectures/Pictures/Pasted%20image%2020261222220343.png)
![Скриншот](../DevOps_Lectures/Pictures/Pasted%20image%2020261222221029.png)
