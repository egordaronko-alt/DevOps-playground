# Домашнее задание к занятию "Ansible. Часть 2" - Даронько Егор


### Инструкция по выполнению домашнего задания

   1. Сделайте `fork` данного репозитория к себе в Github и переименуйте его по названию или номеру занятия, например, https://github.com/имя-вашего-репозитория/git-hw или  https://github.com/имя-вашего-репозитория/7-1-ansible-hw).
   2. Выполните клонирование данного репозитория к себе на ПК с помощью команды `git clone`.
   3. Выполните домашнее задание и заполните у себя локально этот файл README.md:
      - впишите вверху название занятия и вашу фамилию и имя
      - в каждом задании добавьте решение в требуемом виде (текст/код/скриншоты/ссылка)
      - для корректного добавления скриншотов воспользуйтесь [инструкцией "Как вставить скриншот в шаблон с решением](https://github.com/netology-code/sys-pattern-homework/blob/main/screen-instruction.md)
      - при оформлении используйте возможности языка разметки md (коротко об этом можно посмотреть в [инструкции  по MarkDown](https://github.com/netology-code/sys-pattern-homework/blob/main/md-instruction.md))
   4. После завершения работы над домашним заданием сделайте коммит (`git commit -m "comment"`) и отправьте его на Github (`git push origin`);
   5. В личном кабинете прикрепите и отправьте ссылку на решение в виде md-файла в вашем Github.
   6. Любые вопросы по выполнению заданий спрашивайте в разделе “Вопросы по заданию” в личном кабинете.
   
Желаем успехов в выполнении домашнего задания!
   
### Дополнительные материалы, которые могут быть полезны для выполнения задания

1. [Руководство по оформлению Markdown файлов](https://gitverse.ru/netology/sys-pattern-homework/content/main/Markdown-docs.md)

---
### **Задание 1**

**Выполните действия, приложите файлы с плейбуками и вывод выполнения.**

Напишите три плейбука. При написании рекомендуем использовать текстовый редактор с подсветкой синтаксиса YAML.  
Плейбуки должны:

1. Скачать какой-либо архив, создать папку для распаковки и распаковать скаченный архив. Например, можете использовать [официальный сайт](https://kafka.apache.org/downloads) и зеркало Apache Kafka. При этом можно скачать как исходный код, так и бинарные файлы, запакованные в архив — в нашем задании не принципиально.
```yaml
---
- hosts: my
  become: yes
  tasks:
  - name: Create a directory if it does not exist
    ansible.builtin.file:
      path: /home/vagrant/netology_dir
      state: directory
      mode: '0755'
  - name: Download archive
    ansible.builtin.get_url:
      url: https://archive.apache.org/dist/kafka/4.4.0/kafka-4.4.0-src.tgz
      dest: /tmp/kafka-4.4.0-src.tgz
  - name: Unarchive
    ansible.builtin.unarchive:
      src: /tmp/kafka-4.4.0-src.tgz
      dest: /home/vagrant/netology_dir
      remote_src: yes
```
2. Установить пакет tuned из стандартного репозитория вашей ОС. Запустить его, как демон — конфигурационный файл systemd появится автоматически при установке. Добавить tuned в автозагрузку.
```yaml
---
- hosts: my
  become: yes
  tasks:
  - name: Install tuned
    ansible.builtin.apt:
      name: tuned
      state: present
      update_cache: yes
  - name: Start tuned and add to startup
    ansible.builtin.systemd:
      name: tuned
      state: started
      enabled: yes
```
2. Изменить приветствие системы (motd) при входе на любое другое. Пожалуйста, в этом задании используйте переменную для задания приветствия. Переменную можно задавать любым удобным способом.
```yaml
---
- hosts: my
  become: yes
  vars:
    hello_name: "Это Vagrant-машина. Удачной работы!"
  tasks:
  - name: Change motd with custom message
    ansible.builtin.copy:
      content: "{{ welcome_message }}{{ hello_name }}\n"
      dest: /etc/motd
      mode: '0644'
```
### **Задание 2**

**Выполните действия, приложите файлы с модифицированным плейбуком и вывод выполнения.**

Модифицируйте плейбук из пункта 3, задания 1. В качестве приветствия он должен установить IP-адрес и hostname управляемого хоста, пожелание хорошего дня системному администратору.
```yaml
- hosts: my
  become: yes
  vars:
    hello_name: "Это Vagrant-машина. Удачной работы!"
    good_job: "Хорошей работы, системный администратор!"
  tasks:

  - name: Change motd with custom message
    ansible.builtin.copy:
      content: |
        {{ welcome_message }}{{ hello_name }}
        IP: {{ ansible_default_ipv4.address }}
        Hostname: {{ inventory_hostname }}
        {{ good_job }}
      dest: /etc/motd
      mode: '0644'
```
### **Задание 3**

**Выполните действия, приложите архив с ролью и вывод выполнения.**

Ознакомьтесь со статьёй [«Ansible - это вам не bash»](https://habr.com/ru/post/494738/), сделайте соответствующие выводы и не используйте модули shell или command при выполнении задания.

Создайте плейбук, который будет включать в себя одну, созданную вами роль. Роль должна:

1. Установить веб-сервер Apache на управляемые хосты.
2. Сконфигурировать файл index.html c выводом характеристик каждого компьютера как веб-страницу по умолчанию для Apache. Необходимо включить CPU, RAM, величину первого HDD, IP-адрес. Используйте [Ansible facts](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_vars_facts.html) и [jinja2-template](https://linuxways.net/centos/how-to-use-the-jinja2-template-in-ansible/). Необходимо реализовать handler: перезапуск Apache только в случае изменения файла конфигурации Apache.
3. Открыть порт 80, если необходимо, запустить сервер и добавить его в автозагрузку.
4. Сделать проверку доступности веб-сайта (ответ 200, модуль uri).
```yml
#SPDX-License-Identifier: MIT-0
---
# tasks file for netology_role
- name: Apache installing
  apt:
    name:
      - apache2
      - nano
    state: present
    update_cache: yes

- name: Creating index.html from template
  ansible.builtin.template:
    src: index.html.j2
    dest: /var/www/html/index.html
    mode: '0644'
  notify: Restart Apache

- name: Open port 80
  community.general.ufw:
    rule: allow
    port: '80'
    proto: tcp
  ignore_errors: yes

- name: Start apache2 and add to startup
  ansible.builtin.systemd:
      name: apache2
      state: started
      enabled: yes

- name: Response code 200
  ansible.builtin.uri:
    url: http://localhost
    status_code: 200
```
![Скриншот](../DevOps_lectures/Pictures/Pasted%20image%2020261213220455.png)