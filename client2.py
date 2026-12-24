import socket
import threading
from tkinter import *
import tkinter as tk
import tkinter.messagebox
from Cryptodome.Cipher import AES
from Cryptodome.Random import get_random_bytes
from Crypto.PublicKey import RSA
from cryptography.fernet import Fernet
from Crypto.Cipher import PKCS1_OAEP
import win32api


class TkChet:

    def __init__(self, window):
        self.window = window
        self.username_lbl = Label(self.window, text="username", font=16)
        self.username = Entry(self.window, width=10)
        self.password_lbl = Label(self.window, text="password", font=16)
        self.password = Entry(self.window, width=10, show='*')
        self.welcome = Label(self.window, text="welcome", font=16)
        self.log_up = Button(window, text="log up", height=2, width=5, command=self.log_up_details)
        self.log_in = Button(window, text="log in", height=2, width=5, command=self.log_in_details)
        self.change = Button(window, text="change password", command=self.change_password)
        self.countinue = Button(window, text="countinue", command=self.send_new_password)
        self.again_password_lbl = Label(self.window, text="enter again password", font=16)
        self.again_password = Entry(self.window, width=10, show='*')
        self.countinue4 = Button(window, text="countinue", command=self.try_again_old)
        self.end_b = Button(window, text="exit", command=self.end)
        self.options_list = ['1', '2', '3', '4', '5']
        self.value_inside = StringVar()
        self.number_menu = OptionMenu(self.window, self.value_inside, *self.options_list)
        self.search_var = tk.StringVar()
        self.search_var.trace('w', self.update_listbox)
        self.searchbox = tk.Entry(window, textvariable=self.search_var)
        self.listbox = tk.Listbox(window)
        self.number = 0

        self.messages_frame = tkinter.Frame(window)
        self.my_msg = tkinter.StringVar()  # For the messages to be sent.
        self.my_msg.set("Type your messages here.")
        self.scrollbar = tkinter.Scrollbar(self.messages_frame)  # To navigate through past messages.
        self.msg_list = tkinter.Listbox(self.messages_frame, height=15, width=50, yscrollcommand=self.scrollbar.set)
        self.msg = ""

        self.entry_field = tkinter.Entry(window, textvariable=self.my_msg)
        self.entry_field.bind("<Return>", self.choose_people)
        self.choose_button = tkinter.Button(window, text="choose people", command=self.choose_people)
        self.refresh_list = tkinter.Button(window, text="refresh list", command=self.refresh_list)
        self.all_items = ""
        self.connected = ""
        self.list_names = []
        self.decryptor = None
        self.msg1 = ''
        self.send_btn = tkinter.Button(window, text="send", command=self.send_message)
        self.rsa_key = None
        self.encryptor = None
        self.key1 = None
        self.key2 = None
        self.aes_key = None
        self.key1_client = None
        self.key2_client = None
        self.fernet_key_client = None
        self.start_conaction()

    def start_conaction(self):
        """receive RSA and sending AES"""
        self.rsa_key = RSA.importKey(my_socket.recv(1024), passphrase=None)
        self.encryptor = PKCS1_OAEP.new(self.rsa_key)
        self.key1 = get_random_bytes(32)
        self.key2 = get_random_bytes(32)
        self.aes_key = AES.new(self.key1, AES.MODE_EAX, self.key2)
        my_socket.send(self.encryptor.encrypt(self.key1))
        my_socket.recv(1024)
        my_socket.send(self.encryptor.encrypt(self.key2))
        self.log_up.place(x=130, y=80)
        self.log_in.place(x=190, y=80)
        self.end_b.place(x=10, y=10)
        self.welcome.place(x=145, y=40)

    def log_in_details(self):
        """logging in with old user"""
        self.welcome.place_forget()
        self.log_up.place_forget()
        self.countinue.place_forget()
        self.end_b.place(x=10, y=10)
        x = self.aes_key.decrypt(my_socket.recv(1024)).decode()
        self.aes_key = AES.new(self.key1, AES.MODE_EAX, self.key2)
        self.again_password_lbl.place_forget()
        self.again_password.place_forget()
        self.countinue4.place_forget()
        self.password.delete(0, END)
        self.log_in.place_forget()
        self.log_in = Button(window, text="log in", command=self.send)
        self.username_lbl.place(x=100, y=80)
        self.username.place(x=100, y=110)
        self.password_lbl.place(x=100, y=130)
        self.password.place(x=100, y=160)
        self.change.place(x=100, y=220)
        self.log_in.place(x=100, y=190)

    def send(self):
        """sending the information about the old user"""
        d = self.aes_key.encrypt("old user".encode())
        self.aes_key = AES.new(self.key1, AES.MODE_EAX, self.key2)
        my_socket.send(d)
        self.log_in.place_forget()
        self.change.place_forget()
        my_socket.send(self.aes_key.encrypt((str(self.username.get())).encode()))
        self.aes_key = AES.new(self.key1, AES.MODE_EAX, self.key2)
        x = self.aes_key.decrypt(my_socket.recv(1024)).decode()
        self.aes_key = AES.new(self.key1, AES.MODE_EAX, self.key2)
        my_socket.send(self.aes_key.encrypt((str(self.password.get())).encode()))
        self.aes_key = AES.new(self.key1, AES.MODE_EAX, self.key2)
        data = self.aes_key.decrypt(my_socket.recv(1024)).decode()
        self.aes_key = AES.new(self.key1, AES.MODE_EAX, self.key2)
        if data == "the username does not exists":
            win32api.MessageBox(None, "the username does not exists, try to connect again", "warning", 6)
            self.try_again_old()
        elif data == "the password is wrong":
            win32api.MessageBox(None, "the password is wrong, try to connect again", "warning", 6)
            self.try_again_old()
        else:
            my_socket.send(self.aes_key.encrypt("open".encode()))
            self.aes_key = AES.new(self.key1, AES.MODE_EAX, self.key2)
            self.open()

    def try_again_old(self):
        """Retrying to register to the system"""
        my_socket.send(self.aes_key.encrypt("old user".encode()))
        self.aes_key = AES.new(self.key1, AES.MODE_EAX, self.key2)
        self.log_in = Button(window, text="log in", command=self.send)
        self.username_lbl.place(x=100, y=80)
        self.username.place(x=100, y=110)
        self.password_lbl.place(x=100, y=130)
        self.password.place(x=100, y=160)
        self.change.place(x=100, y=220)
        self.log_in.place(x=100, y=190)

    def log_up_details(self):
        """creating a new user"""
        self.welcome.place_forget()
        self.aes_key = AES.new(self.key1, AES.MODE_EAX, self.key2)
        x = self.aes_key.decrypt(my_socket.recv(1024)).decode()
        self.aes_key = AES.new(self.key1, AES.MODE_EAX, self.key2)
        self.end_b.place(x=10, y=10)
        self.change.place_forget()
        self.log_in.place_forget()
        my_socket.send(self.aes_key.encrypt("new user".encode()))
        self.aes_key = AES.new(self.key1, AES.MODE_EAX, self.key2)
        d = self.aes_key.decrypt(my_socket.recv(1024)).decode()
        self.aes_key = AES.new(self.key1, AES.MODE_EAX, self.key2)
        self.log_up.place_forget()
        self.log_in.place_forget()
        self.log_up = Button(window, text="sign up", command=self.enter_new)
        self.log_up.place(x=100, y=240)
        self.username_lbl.place(x=100, y=80)
        self.username.place(x=100, y=110)
        self.password_lbl.place(x=100, y=130)
        self.password.place(x=100, y=160)
        self.again_password_lbl.place(x=100, y=180)
        self.again_password.place(x=100, y=210)

    def enter_new(self):
        """sending the information about the new user"""
        self.log_up.place_forget()
        if str(self.again_password.get()) != str(self.password.get()):
            win32api.MessageBox(None, "the passwords are not the same", "warning", 6)
            self.try_again_new()
        else:
            my_socket.send(self.aes_key.encrypt((str(self.username.get())).encode()))
            self.aes_key = AES.new(self.key1, AES.MODE_EAX, self.key2)
            data = self.aes_key.decrypt(my_socket.recv(1024)).decode()
            self.aes_key = AES.new(self.key1, AES.MODE_EAX, self.key2)
            my_socket.send(self.aes_key.encrypt((str(self.password.get())).encode()))
            self.aes_key = AES.new(self.key1, AES.MODE_EAX, self.key2)
            d = self.aes_key.decrypt(my_socket.recv(1024)).decode()
            self.aes_key = AES.new(self.key1, AES.MODE_EAX, self.key2)
            if d == "exist":
                win32api.MessageBox(None, "the username exists", "warning", 6)
                self.try_again_new()
            else:
                my_socket.send(self.aes_key.encrypt("open".encode()))
                self.aes_key = AES.new(self.key1, AES.MODE_EAX, self.key2)
                self.open()

    def try_again_new(self):
        """Retrying to register to the system"""
        self.log_up = Button(window, text="sign up", command=self.enter_new)
        self.log_up.place(x=100, y=240)
        self.username_lbl.place(x=100, y=80)
        self.username.place(x=100, y=110)
        self.password_lbl.place(x=100, y=130)
        self.password.place(x=100, y=160)
        self.again_password_lbl.place(x=100, y=180)
        self.again_password.place(x=100, y=210)

    def change_password(self):
        """changing the password"""
        self.log_up.place_forget()
        self.password.place_forget()
        self.username.place_forget()
        self.log_in.place_forget()
        self.change.place_forget()
        my_socket.send(self.aes_key.encrypt("changing password".encode()))
        self.aes_key = AES.new(self.key1, AES.MODE_EAX, self.key2)
        self.username_lbl.place(x=100, y=80)
        self.username.place(x=100, y=110)
        self.password_lbl.place(x=100, y=130)
        self.password.place(x=100, y=160)
        self.countinue.place(x=100, y=190)

    def send_new_password(self):
        """sending the new password"""
        self.countinue.place_forget()
        my_socket.send(self.aes_key.encrypt((str(self.username.get())).encode()))
        self.aes_key = AES.new(self.key1, AES.MODE_EAX, self.key2)
        data = self.aes_key.decrypt(my_socket.recv(1024)).decode()
        self.aes_key = AES.new(self.key1, AES.MODE_EAX, self.key2)
        my_socket.send(self.aes_key.encrypt((str(self.password.get())).encode()))
        self.aes_key = AES.new(self.key1, AES.MODE_EAX, self.key2)
        data = self.aes_key.decrypt(my_socket.recv(1024)).decode()
        self.aes_key = AES.new(self.key1, AES.MODE_EAX, self.key2)
        self.log_in = Button(window, text="log in", command=self.send)
        self.username_lbl.place(x=100, y=80)
        self.username.place(x=100, y=110)
        self.password_lbl.place(x=100, y=130)
        self.password.place(x=100, y=160)
        self.change.place(x=100, y=220)
        self.log_in.place(x=100, y=190)

    def update_listbox(self):
        """updating the listbox"""
        self.all_items = self.listbox.get(0, tk.END)
        search_term = self.search_var.get()
        self.listbox.delete(0, tk.END)
        for item in self.all_items:
            if search_term.lower() in item.lower():
                self.listbox.insert(tk.END, item)

    def open(self):
        """receive the names that are connected and opens the window of the chet"""
        d = self.aes_key.decrypt(my_socket.recv(1024)).decode()
        self.list_names = d.split(",")
        for i in self.list_names:
            self.listbox.insert(tk.END, i)

        self.scrollbar.pack(side=tkinter.RIGHT, fill=tkinter.Y)
        self.msg_list.pack(side=tkinter.LEFT, fill=tkinter.BOTH)
        self.msg_list.pack()
        self.messages_frame.pack()
        self.entry_field.pack()
        self.choose_button.pack()
        self.send_btn.pack()
        self.listbox.pack()
        self.refresh_list.pack()
        t = threading.Thread(target=self.receive)
        t.start()

    def receive(self):
        """Handles receiving of messages."""
        while True:
            try:
                self.msg1 = my_socket.recv(1024)
            except:
                exit(0)
            try:
                self.msg1 = self.msg1.split('+'.encode())
                if self.msg1[0] == "refresh".encode():
                    self.msg1 = self.msg1[1].decode()
                    self.list_names = self.msg1.split(",")
                    self.listbox.delete(0, tk.END)
                    for i in self.list_names:
                        self.listbox.insert(tk.END, i)
                    self.update_listbox()
                    self.listbox.pack()
                    self.refresh_list.pack()

                if self.msg1[0] == "print".encode():
                    self.key1_client = self.msg1[2]
                    self.fernet_key_client = Fernet(self.key1_client)
                    # self.key1_client = self.msg1[2]
                    # self.key2_client = self.msg1[3]
                    # self.aes_key_client = AES.new(self.key1_client, AES.MODE_EAX, self.key2_client)
                    # msg = self.aes_key_client.decrypt(self.msg1[1]).decode()
                    msg = self.fernet_key_client.decrypt(self.msg1[1]).decode()
                    self.connected = self.msg1[3].decode().split(',')
                    self.msg_list.insert(tkinter.END, msg)

            except:
                self.connected = self.msg1[0].decode().split(',')
                self.key1_client = self.msg1[1]
                self.fernet_key_client = Fernet(self.key1_client)

    def choose_people(self):
        """Handles sending of the people that were chosen."""
        self.msg = self.my_msg.get()
        self.my_msg.set("")  # Clears input field.
        if self.msg == "quit":
            my_socket.close()
            window.quit()
        list_name = []
        self.msg = (self.username.get() + ": " + self.msg)
        for i in self.listbox.curselection():
            list_name.append(self.listbox.get(i))
        list_name.append(self.username.get())
        list_name = ','.join(list_name)
        self.connected = list_name
        self.aes_key = AES.new(self.key1, AES.MODE_EAX, self.key2)
        self.key1_client = Fernet.generate_key()
        self.fernet_key_client = Fernet(self.key1_client)
        # self.key1_client = get_random_bytes(32)
        # self.key2_client = get_random_bytes(32)
        # self.aes_key_client = AES.new(self.key1_client, AES.MODE_EAX, self.key2_client)
        # my_socket.send(self.aes_key.encrypt(list_name.encode()) + "+".encode() + self.key1_client + self.key2_client)
        my_socket.send(self.aes_key.encrypt(list_name.encode()) + "+".encode() + self.key1_client)

    def send_message(self):
        """sending the message"""
        self.msg = self.my_msg.get()
        self.my_msg.set("")  # Clears input field.
        if self.msg == "quit":
            self.end()
        self.msg = (self.username.get() + ": " + self.msg)
        self.key1_client = Fernet.generate_key()
        self.fernet_key_client = Fernet(self.key1_client)
        # self.key1_client = get_random_bytes(32)
        # self.key2_client = get_random_bytes(32)
        # self.aes_key_client = AES.new(self.key1_client, AES.MODE_EAX, self.key2_client)
        # self.msg = self.aes_key_client.encrypt(self.msg.encode())
        self.msg = self.fernet_key_client.encrypt(self.msg.encode())
        try:
            self.names = self.connected
            self.names = self.connected.split(',')
            # my_socket.send("reply+".encode() + self.msg + "+".encode() + self.connected.encode() + "+".encode() + self.key1_client + "+".encode() + self.key2_client)
            my_socket.send("reply+".encode() + self.msg + "+".encode() + self.connected.encode() + "+".encode() + self.key1_client)
        except:
            self.names = self.connected
            self.names = ",".join(self.connected)
            # my_socket.send("reply+".encode() + self.msg + "+".encode() + self.names.encode() + "+".encode() + self.key1_client + "+".encode() + self.key2_client)
            my_socket.send("reply+".encode() + self.msg + "+".encode() + self.names.encode() + "+".encode() + self.key1_client)

    def refresh_list(self):
        """ask to refresh the list of people that are connected"""
        my_socket.send("refresh".encode())

    def end(self):
        """close the window"""
        my_socket.send("bye".encode())
        my_socket.close()
        exit(0)


if __name__ == '__main__':
    my_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    my_socket.connect(('127.0.0.1', 8001))
    window = tk.Tk()
    window.title("secure chat")
    window.minsize(width=400, height=450)
    s = TkChet(window)
    window.mainloop()
