import tkinter as tk
import customtkinter as ctk
from tkinter import messagebox
import mysql.connector
import bcrypt
import os
import shutil
import uuid
from tkinter import filedialog

# MySQL Config
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "",
    "database": "book_borrowing_system"
}

def connect_db():
    return mysql.connector.connect(**DB_CONFIG)

# --- Registration Window ---
class RegisterApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Register")
        self.geometry("500x500")
        self.build_ui()

    def build_ui(self):
        ctk.CTkLabel(self, text="Register", font=ctk.CTkFont(size=24, weight="bold")).pack(pady=20)

        self.full_name = ctk.CTkEntry(self, placeholder_text="Full Name", width=300)
        self.full_name.pack(pady=10)

        self.course_sec = ctk.CTkEntry(self, placeholder_text="Course & Section", width=300)
        self.course_sec.pack(pady=10)

        self.student_id = ctk.CTkEntry(self, placeholder_text="Student ID", width=300)
        self.student_id.pack(pady=10)

        self.email = ctk.CTkEntry(self, placeholder_text="Email", width=300)
        self.email.pack(pady=10)

        self.password = ctk.CTkEntry(self, placeholder_text="Password", show="*", width=300)
        self.password.pack(pady=10)

        ctk.CTkButton(self, text="Register", command=self.register_user).pack(pady=20)

        # New: Go to login button
        ctk.CTkButton(self, text="Already have an account? Login", command=self.open_login, fg_color="gray", hover_color="black").pack()

    def register_user(self):
        full_name = self.full_name.get().strip()
        course_sec = self.course_sec.get().strip()
        student_id = self.student_id.get().strip()
        email = self.email.get().strip()
        password = self.password.get().strip()

        if not (full_name and course_sec and student_id and email and password):
            messagebox.showerror("Error", "All fields are required.")
            return

        if save_user(full_name, course_sec, student_id, email, password):
            messagebox.showinfo("Success", "Registration successful!")
            self.destroy()
            LoginApp().mainloop()
        else:
            messagebox.showerror("Error", "Student ID already registered.")

    def open_login(self):
        self.destroy()
        LoginApp().mainloop()



# --- Save new user ---
def save_user(full_name, course_sec, student_id, email, password, role = "student"):
    hashed_pw = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    try:
        conn = connect_db()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO users (full_name, course_sec, student_id, email, password, role)
            VALUES (%s, %s, %s, %s, %s, %s)
        ''', (full_name, course_sec, student_id, email, hashed_pw, role))
        conn.commit()
        return True
    except mysql.connector.IntegrityError:
        return False
    finally:
        cursor.close()
        conn.close()


# --- Login Window ---
class LoginApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Login")
        self.geometry("400x350")
        self.build_ui()

    def build_ui(self):
        ctk.CTkLabel(self, text="Login", font=ctk.CTkFont(size=24, weight="bold")).pack(pady=20)

        self.student_id = ctk.CTkEntry(self, placeholder_text="Student ID/Staff ID", width=280)
        self.student_id.pack(pady=10)

        self.password = ctk.CTkEntry(self, placeholder_text="Password", show="*", width=280)
        self.password.pack(pady=10)

        ctk.CTkButton(self, text="Login", command=self.login_user).pack(pady=20)
        ctk.CTkButton(self, text="Don't have an account? Register here", command=self.open_register, fg_color="gray", hover_color="black").pack(pady=10)
        ctk.CTkButton(self, text="Forgot Password?", command=self.open_forgot_password, fg_color="transparent", hover_color="black").pack(pady=5)
     
    



    


     
    def open_forgot_password(self):
        self.withdraw()
        ForgotPasswordWindow(self).mainloop()   
            
    def open_register(self):
        self.destroy()
        RegisterApp().mainloop()

    def login_user(self):
        student_id = self.student_id.get().strip()
        password = self.password.get().strip()
                
        if not (student_id and password):
            messagebox.showerror("Error", "Please enter both ID and password.")
            return

        full_name, role = check_login(student_id, password)
        if full_name:
            messagebox.showinfo("Login Success", f"Welcome, {full_name} ({role})!")
            self.destroy()
            DashboardApp(full_name, role, student_id).mainloop()
        else:
            messagebox.showerror("Login Failed", "Invalid ID or password.")

# --- Login validation ---
def check_login(student_id, password):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT full_name, password, role FROM users WHERE student_id = %s", (student_id,))
    result = cursor.fetchone()
    cursor.close()
    conn.close()

    if result:
        full_name, hashed_pw, role = result
        if bcrypt.checkpw(password.encode('utf-8'), hashed_pw.encode('utf-8')):
            return full_name, role
    return None, None

            
class ForgotPasswordWindow(ctk.CTk):
    def __init__(self, parent):
        super().__init__()
        self.parent = parent
        self.title("Reset Password")
        self.geometry("400x350")
        self.build_ui()

    def build_ui(self):
        ctk.CTkLabel(self, text="Reset Your Password", font=ctk.CTkFont(size=18, weight="bold")).pack(pady=20)

        self.student_id_entry = ctk.CTkEntry(self, placeholder_text="Student ID", width=280)
        self.student_id_entry.pack(pady=10)

        self.email_entry = ctk.CTkEntry(self, placeholder_text="Registered Email", width=280)
        self.email_entry.pack(pady=10)

        self.new_pass_entry = ctk.CTkEntry(self, placeholder_text="New Password", show="*", width=280)
        self.new_pass_entry.pack(pady=10)

        self.confirm_pass_entry = ctk.CTkEntry(self, placeholder_text="Confirm Password", show="*", width=280)
        self.confirm_pass_entry.pack(pady=10)

        ctk.CTkButton(self, text="Reset Password", command=self.reset_password).pack(pady=15)
        ctk.CTkButton(self, text="Back to Login", command=self.back_to_login, fg_color="gray").pack()

    def reset_password(self):
        student_id = self.student_id_entry.get().strip()
        email = self.email_entry.get().strip()
        new_password = self.new_pass_entry.get().strip()
        confirm_password = self.confirm_pass_entry.get().strip()

        if not (student_id and email and new_password and confirm_password):
            messagebox.showerror("Error", "All fields are required.")
            return

        if new_password != confirm_password:
            messagebox.showerror("Error", "Passwords do not match.")
            return

        conn = connect_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE student_id = %s AND email = %s", (student_id, email))
        user = cursor.fetchone()

        if not user:
            messagebox.showerror("Error", "Invalid student ID or email.")
        else:
            hashed_pw = bcrypt.hashpw(new_password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
            cursor.execute("UPDATE users SET password = %s WHERE student_id = %s", (hashed_pw, student_id))
            conn.commit()
            messagebox.showinfo("Success", "Password updated successfully.")
            self.back_to_login()

        cursor.close()
        conn.close()

    def back_to_login(self):
        self.destroy()
        self.parent.deiconify()


# --- Dashboard Window ---
class DashboardApp(ctk.CTk):
    def __init__(self, full_name, role="student", student_id=None):
        super().__init__()
        self.full_name = full_name
        self.role = role
        self.student_id = student_id
        self.title(f"Dashboard - {role.capitalize()}")
        self.geometry("700x450")

        welcome_text = f"Welcome, {full_name} ({role.capitalize()})"
        ctk.CTkLabel(self, text=welcome_text, font=ctk.CTkFont(size=20, weight="bold")).pack(pady=20)

        if role == "admin":
            ctk.CTkButton(self, text="Create Librarian", command=self.create_librarian).pack(pady=10)
            ctk.CTkButton(self, text="Manage Students", command=self.manage_students).pack(pady=10)
            ctk.CTkButton(self, text="Edit/Delete Book", command=self.edit_book).pack(pady=10)
            ctk.CTkButton(self, text="Add Book", command=self.add_book).pack(pady=10)
        
        elif role == "student":
            ctk.CTkButton(self, text="👤 Profile", command=self.open_profile).pack(pady=10)
            ctk.CTkButton(self, text="Borrow a Book", command=self.open_borrow_window).pack(pady=10)
            ctk.CTkButton(self, text="Cancel Request", command=self.open_edit_cancel_request).pack(pady=10)
            ctk.CTkButton(self, text="View Status", command=self.view_status).pack(pady=10)
        elif role == "librarian":
            ctk.CTkButton(self, text="👤 Profile", command=self.open_librarian_profile).pack(pady=10)
            ctk.CTkButton(self, text="Add Book", command=self.add_book).pack(pady=10)
            ctk.CTkButton(self, text="Edit/Delete Book", command=self.edit_book).pack(pady=10)
            ctk.CTkButton(self, text="Approve/Reject Requests", command=self.manage_requests).pack(pady=10)
            ctk.CTkButton(self, text="Borrowed Books", command=self.open_borrowed_books_window).pack(pady=10)
        
        ctk.CTkButton(self, text="Logout", command=self.logout).pack(pady=30)
    
    
    def create_librarian(self):
        create_window = ctk.CTkToplevel(self)
        create_window.title("Create Librarian Account")
        create_window.geometry("400x400")
        create_window.transient(self)       
        create_window.grab_set()            
        create_window.focus_force()         
        create_window.lift()  

        ctk.CTkLabel(create_window, text="Full Name:").pack(pady=5)
        full_name_entry = ctk.CTkEntry(create_window)
        full_name_entry.pack()

        ctk.CTkLabel(create_window, text="Staff ID:").pack(pady=5)
        student_id_entry = ctk.CTkEntry(create_window)
        student_id_entry.pack()
        
        ctk.CTkLabel(create_window, text="Email:").pack(pady=5)
        email_entry = ctk.CTkEntry(create_window)
        email_entry.pack()
        
        ctk.CTkLabel(create_window, text="Password:").pack(pady=5)
        password_entry = ctk.CTkEntry(create_window, show="*")
        password_entry.pack()

        def save_librarian():
            name = full_name_entry.get()
            student_id = student_id_entry.get()
            email = email_entry.get()
            
            password = password_entry.get()
            

            if name and student_id and password:
                password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
                conn = connect_db()
                cursor = conn.cursor()
                cursor.execute("INSERT INTO users (full_name, student_id, email, password, role) VALUES (%s, %s, %s, %s, %s)",
                            (name, student_id, email, password, 'librarian'))
                conn.commit()
                conn.close()
                messagebox.showinfo("Success", "Librarian account created successfully!")
                create_window.destroy()
            else:
                messagebox.showerror("Error", "All fields are required.")

        ctk.CTkButton(create_window, text="Create", command=save_librarian).pack(pady=20)
        
        


    def manage_students(self):
        manage_window = ctk.CTkToplevel(self)
        manage_window.title("Manage Students")
        manage_window.geometry("600x400")
        manage_window.transient(self)       
        manage_window.grab_set()            
        manage_window.focus_force()         
        manage_window.lift()

        table_frame = ctk.CTkFrame(manage_window)
        table_frame.pack(fill="both", expand=True, padx=10, pady=10)
        

        def refresh_student_list():
            for widget in table_frame.winfo_children():
                widget.destroy()

            students = get_all_students()
            if not students:
                ctk.CTkLabel(table_frame, text="No student accounts found.").pack(pady=10)
                return

            for student_id, full_name, username in students:
                row = ctk.CTkFrame(table_frame)
                row.pack(fill="x", pady=2, padx=5)

                ctk.CTkLabel(row, text=f"{full_name} ({username})", anchor="w").pack(side="left", padx=10, fill="x", expand=True)
                ctk.CTkButton(row, text="Edit", width=60, command=lambda sid=student_id: edit_student(sid, refresh_student_list)).pack(side="right", padx=5)
                ctk.CTkButton(row, text="Delete", width=60, command=lambda sid=student_id: delete_student(sid, refresh_student_list)).pack(side="right", padx=5)

        def get_all_students():
            conn = connect_db()
            cursor = conn.cursor()
            cursor.execute("SELECT id, full_name, student_id FROM users WHERE role = 'student'")
            students = cursor.fetchall()
            conn.close()
            return students

        def delete_student(student_id, refresh_callback):
            confirm = messagebox.askyesno("Delete Student", "Are you sure you want to delete this student?")
            if confirm:
                conn = connect_db()
                cursor = conn.cursor()
                cursor.execute("DELETE FROM users WHERE id = %s", (student_id,))
                conn.commit()
                conn.close()
                refresh_callback()
                messagebox.showinfo("Deleted", "Student account has been deleted.")

        def edit_student(student_id, refresh_callback): 
                edit_window = ctk.CTkToplevel()
                edit_window.title("Edit Student")
                edit_window.geometry("300x250")
                edit_window.transient(self)  # Attach to parent

                try:
                    edit_window.grab_set()  # Try to make modal
                except tk.TclError:
                    pass  # If grab fails (due to existing grab), skip it

                edit_window.focus_force()
                edit_window.lift()

                conn = connect_db()
                cursor = conn.cursor()
                cursor.execute("SELECT full_name, student_id FROM users WHERE id = %s", (student_id,))
                student = cursor.fetchone()
                conn.close()

                full_name_entry = ctk.CTkEntry(edit_window, placeholder_text="Full Name")
                full_name_entry.insert(0, student[0])
                full_name_entry.pack(pady=10)

                student_id_entry = ctk.CTkEntry(edit_window, placeholder_text="Student ID")
                student_id_entry.insert(0, student[1])
                student_id_entry.pack(pady=10)

                def save_changes():
                    new_name = full_name_entry.get()
                    new_student_id = student_id_entry.get()

                    if new_name and new_student_id:
                        conn = connect_db()
                        cursor = conn.cursor()
                        cursor.execute(
                            "UPDATE users SET full_name = %s, student_id = %s WHERE id = %s",
                            (new_name, new_student_id, student_id)
                        )
                        conn.commit()
                        conn.close()
                        edit_window.destroy()
                        refresh_callback()
                        messagebox.showinfo("Updated", "Student details updated.")
                    else:
                        messagebox.showerror("Error", "All fields are required.")

                ctk.CTkButton(edit_window, text="Save Changes", command=save_changes).pack(pady=20)
                    
        refresh_student_list()
    
    def open_profile(self):
        self.withdraw()
        ProfileWindow(self.student_id, self).mainloop()
        
    def open_librarian_profile(self):
        self.withdraw()
        LibrarianProfileWindow(self.student_id, self).mainloop()

    
    def open_edit_cancel_request(self):
        self.withdraw()
        edit_window = EditCancelRequestWindow(self.student_id, self)
        edit_window.mainloop()
        self.deiconify()
    
    def open_borrow_window(self):
        self.withdraw()
        borrow_window = BorrowBooksWindow(self.student_id, self.full_name, self.role)
        borrow_window.mainloop()
        self.deiconify()    
    
    def view_status(self):
        self.withdraw()
        viewStatus_window = ViewStatusWindow(self.student_id, self)
        viewStatus_window.mainloop()
        self.deiconify()
        
    def add_book(self):
        AddBookWindow(self).mainloop()


    def manage_requests(self):
        self.withdraw()
        ManageRequestsWindow(self.student_id, self).mainloop()
    
    def edit_book(self):
        self.withdraw()
        EditDeleteBookWindow(self).mainloop()
    
    def open_borrowed_books_window(self):
        self.withdraw()
        BorrowedBooksWindow(self).mainloop()
            
    def logout(self):
        self.destroy()
        LoginApp().mainloop()

class ProfileWindow(ctk.CTk):
    def __init__(self, student_id, dashboard_window):
        super().__init__()
        self.student_id = student_id
        self.dashboard_window = dashboard_window
        self.title("Your Profile")
        self.geometry("850x780")

        ctk.CTkLabel(self, text="Profile Information", font=ctk.CTkFont(size=20)).pack(pady=10)

        
        self.full_name_label = ctk.CTkLabel(self, text="")
        self.full_name_label.pack(pady=10)

        self.student_id_label = ctk.CTkLabel(self, text=f"Student ID: {self.student_id}")
        self.student_id_label.pack(pady=10)

        self.course_sec_label = ctk.CTkLabel(self, text="")
        self.course_sec_label.pack(pady=10)

        self.email_label = ctk.CTkLabel(self, text="")
        self.email_label.pack(pady=10)

        
        self.load_user_data()

        ctk.CTkButton(self, text="Edit Info", command=self.open_edit_info_window).pack(pady=10)
        ctk.CTkButton(self, text="Change Password", command=self.change_password).pack(pady=10)
    
        ctk.CTkLabel(self, text="Approved Borrowed Books", font=ctk.CTkFont(size=16)).pack(pady=(20, 10))
        self.borrowed_books_frame = ctk.CTkScrollableFrame(self, width=550, height=250)
        self.borrowed_books_frame.pack()

        self.load_borrowed_books()
        ctk.CTkButton(self, text="← Back", command=self.go_back).pack(pady=25)
   
    def load_borrowed_books(self):
        conn = connect_db()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                SELECT b.title, r.date_borrowed, r.due_date, l.full_name AS librarian
                FROM borrow_requests r
                JOIN books b ON r.book_id = b.book_id
                JOIN users l ON r.approved_by = l.student_id
                WHERE r.student_id = %s AND r.status = 'approved'
            """, (self.student_id,))
            rows = cursor.fetchall()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load borrowed books: {e}")
            return
        finally:
            cursor.close()
            conn.close()

        if not rows:
            ctk.CTkLabel(self.borrowed_books_frame, text="No approved books yet.").pack()
            return

        for title, borrow_date, due_date, librarian in rows:
            text = f"📘 {title} | {borrow_date} → {due_date} | Approved by: {librarian}"
            ctk.CTkLabel(self.borrowed_books_frame, text=text, anchor="w", justify="left").pack(pady=2, padx=10, anchor="w")     
    
    
    
    def load_user_data(self):
        conn = connect_db()
        cursor = conn.cursor()
        cursor.execute("SELECT full_name, course_sec, email FROM users WHERE student_id = %s", (self.student_id,))
        user = cursor.fetchone()
        cursor.close()
        conn.close()

        if user:
            self.full_name_label.configure(text=f"Full Name: {user[0]}")
            self.course_sec_label.configure(text=f"Course & Section: {user[1]}")
            self.email_label.configure(text=f"Email: {user[2]}")
    
        
    
    def open_edit_info_window(self):
        EditInfoWindow(self.student_id, self).mainloop()
    
    def change_password(self):
        ChangePasswordWindow(self.student_id)

    def go_back(self):
        self.destroy()
        self.dashboard_window.deiconify()


class EditInfoWindow(ctk.CTk):
    def __init__(self, student_id, parent_window):
        super().__init__()
        self.student_id = student_id
        self.parent_window = parent_window
        self.title("Edit Profile Info")
        self.geometry("400x400")
        self.build_ui()
        self.load_user_data()

    def build_ui(self):
        ctk.CTkLabel(self, text="Edit Your Info", font=ctk.CTkFont(size=18, weight="bold")).pack(pady=20)

        self.full_name_entry = ctk.CTkEntry(self, placeholder_text="", width=280)
        self.full_name_entry.pack(pady=10)

        self.course_sec_entry = ctk.CTkEntry(self, placeholder_text="", width=280)
        self.course_sec_entry.pack(pady=10)

        self.email_entry = ctk.CTkEntry(self, placeholder_text="", width=280)
        self.email_entry.pack(pady=10)
        
        ctk.CTkButton(self, text="Save Changes", command=self.save_changes).pack(pady=20)
        ctk.CTkButton(self, text="Cancel", command=self.destroy, fg_color="gray").pack()

    def load_user_data(self):
        conn = connect_db()
        cursor = conn.cursor()
        cursor.execute("SELECT full_name, course_sec, email FROM users WHERE student_id = %s", (self.student_id,))
        user = cursor.fetchone()
        cursor.close()
        conn.close()

        if user:
            self.full_name_entry.insert(0, user[0])
            self.course_sec_entry.insert(0, user[1])
            self.email_entry.insert(0, user[2])

    def save_changes(self):
        full_name = self.full_name_entry.get().strip()
        course_sec = self.course_sec_entry.get().strip()
        email = self.email_entry.get().strip()

        if not (full_name and course_sec and email):
            messagebox.showerror("Error", "All fields are required.")
            return

        conn = connect_db()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                UPDATE users SET full_name = %s, course_sec = %s, email = %s
                WHERE student_id = %s
            """, (full_name, course_sec, email, self.student_id))
            conn.commit()
            messagebox.showinfo("Success", "Profile updated successfully.")
            self.parent_window.load_user_data()
            self.destroy()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to update info: {e}")
        finally:
            cursor.close()
            conn.close()




class ChangePasswordWindow(ctk.CTkToplevel):
    def __init__(self, student_id):
        super().__init__()
        self.student_id = student_id
        self.title("Change Password")
        self.geometry("400x350")
        self.grab_set()

        ctk.CTkLabel(self, text="Change Password", font=ctk.CTkFont(size=18)).pack(pady=20)

        self.old_pw = ctk.CTkEntry(self, placeholder_text="Current Password", show="*")
        self.old_pw.pack(pady=10)

        self.new_pw = ctk.CTkEntry(self, placeholder_text="New Password", show="*")
        self.new_pw.pack(pady=10)

        self.confirm_pw = ctk.CTkEntry(self, placeholder_text="Confirm New Password", show="*")
        self.confirm_pw.pack(pady=10)

        ctk.CTkButton(self, text="Update Password", command=self.update_password).pack(pady=20)
        ctk.CTkButton(self, text="Cancel", command=self.destroy, fg_color="gray").pack()

    def update_password(self):
        old_pw = self.old_pw.get().strip()
        new_pw = self.new_pw.get().strip()
        confirm_pw = self.confirm_pw.get().strip()

        if not old_pw or not new_pw or not confirm_pw:
            messagebox.showerror("Error", "All fields are required.")
            return

        if new_pw != confirm_pw:
            messagebox.showerror("Error", "New passwords do not match.")
            return

        try:
            conn = connect_db()
            cursor = conn.cursor()
            cursor.execute("SELECT password FROM users WHERE student_id = %s", (self.student_id,))
            result = cursor.fetchone()
            if result and bcrypt.checkpw(old_pw.encode('utf-8'), result[0].encode('utf-8')):
                hashed_pw = bcrypt.hashpw(new_pw.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
                cursor.execute("UPDATE users SET password = %s WHERE student_id = %s", (hashed_pw, self.student_id))
                conn.commit()
                messagebox.showinfo("Success", "Password updated successfully!")
                self.destroy()
            else:
                messagebox.showerror("Error", "Current password is incorrect.")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to update password: {e}")
        finally:
            cursor.close()
            conn.close()
    

        
class BorrowBooksWindow(ctk.CTk):
    def __init__(self, student_id, full_name, role):
        super().__init__()
        self.student_id = student_id
        self.full_name = full_name
        self.role = role
        self.selected_book_id = None
        self.title("Borrow Books")
        self.geometry("600x500")

        ctk.CTkLabel(self, text="Available Books", font=ctk.CTkFont(size=20)).pack(pady=20)

        self.books_container = ctk.CTkScrollableFrame(self)
        self.books_container.pack(fill="both", expand=True, padx=20)

        self.load_books()

        ctk.CTkButton(self, text="← Back", command=self.go_back).pack(pady=10)
        
    def load_books(self):
        try:
            conn = connect_db()
            cursor = conn.cursor()
            cursor.execute("""
                SELECT book_id, title, author, available_copies
                FROM books
                WHERE available_copies > 0
            """)
            books = cursor.fetchall()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load books: {e}")
            return
        finally:
            cursor.close()
            conn.close()

        if not books:
            ctk.CTkLabel(self.books_container, text="No books available.").pack(pady=10)
            return

        for book_id, title, author, available_copies in books:  
            frame = ctk.CTkFrame(self.books_container)
            frame.pack(fill="x", pady=5, padx=10)

            book_info = f"{title} by {author} ({available_copies} available)"
            ctk.CTkLabel(frame, text=book_info, anchor="w").pack(side="left", padx=10)

            ctk.CTkButton(
                frame,
                text="View Details",
                command=lambda b_id=book_id: self.show_book_details(b_id)
            ).pack(side="right", padx=10)

        
       
    
    def show_book_details(self, book_id):
        self.select_book(book_id)

        details_window = ctk.CTkToplevel(self)
        details_window.title("Book Details")
        details_window.geometry("700x720")
        details_window.transient(self)
        details_window.grab_set()
        details_window.focus()

        # --- Fetch book info ---
        try:
            conn = connect_db()
            cursor = conn.cursor()
            cursor.execute("""
                SELECT title, author, available_copies, image_path
                FROM books
                WHERE book_id = %s
            """, (book_id,))
            result = cursor.fetchone()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load book details: {e}")
            details_window.destroy()
            return
        finally:
            cursor.close()
            conn.close()

        if not result:
            messagebox.showerror("Error", "Book not found.")
            details_window.destroy()
            return

        title, author, available_copies, image_path = result

        # Normalize the path to handle mixed slashes
        if image_path:
            image_full_path = os.path.normpath(os.path.join(os.getcwd(), image_path))
        else:
            image_full_path = None

        # --- Create a frame for content ---
        content_frame = ctk.CTkFrame(details_window)
        content_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # --- Image Display using PIL.ImageTk ---
        try:
            if image_full_path and os.path.isfile(image_full_path):
                print(f"Loading image from: {image_full_path}")

                from PIL import Image, ImageTk
                pil_img = Image.open(image_full_path).resize((450, 460))
                img = ImageTk.PhotoImage(pil_img)

                # Create image container
                img = ImageTk.PhotoImage(pil_img, master=details_window)

                #Create image frame
                img_frame = ctk.CTkFrame(content_frame)
                img_frame.pack(pady=10)

                # Display image using CTkLabel
                img_label = ctk.CTkLabel(img_frame, image=img, text="")
                img_label.image = img  # Prevent garbage collection
                img_label.pack()
            else:
                ctk.CTkLabel(content_frame, text="No image available").pack(pady=10)

        except Exception as e:
            import traceback
            print("[Image Error] Could not open image:", e)
            traceback.print_exc()

        # --- Book Info Labels ---
        ctk.CTkLabel(content_frame, text=f"Title: {title}").pack(pady=5)
        ctk.CTkLabel(content_frame, text=f"Author: {author}").pack(pady=5)
        ctk.CTkLabel(content_frame, text=f"Available Copies: {available_copies}").pack(pady=5)

        ctk.CTkButton(content_frame, text="Borrow This Book",
                    command=lambda: self.borrow_book(details_window)).pack(pady=15)
        ctk.CTkButton(content_frame, text="Back",
                    command=details_window.destroy).pack(pady=5)

        
    
    def borrow_book(self, window):
        if self.selected_book_id is None:
            messagebox.showerror("Error", "No book selected.")
            return

        try:
            conn = connect_db()
            cursor = conn.cursor()

            # Check available copies
            cursor.execute("SELECT available_copies FROM books WHERE book_id = %s", (self.selected_book_id,))
            result = cursor.fetchone()
            if result and result[0] > 0:
                # ✅ Insert with status = 'pending'
                cursor.execute("""
                    INSERT INTO borrow_requests (student_id, book_id, date_borrowed, due_date, status)
                    VALUES (%s, %s, NOW(), DATE_ADD(NOW(), INTERVAL 7 DAY), 'pending')
                """, (self.student_id, self.selected_book_id))
                    
                cursor.execute("""
                    UPDATE books SET available_copies = available_copies - 1 WHERE book_id = %s
                """, (self.selected_book_id,))
                    
                conn.commit()
                messagebox.showinfo("Success", "Book request submitted!")
                window.destroy()
            else:
                messagebox.showwarning("Unavailable", "This book is currently not available.")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to borrow book: {e}")
        finally:
            cursor.close()
            conn.close()

    


    def select_book(self, book_id):
        self.selected_book_id = book_id
    
        
    def go_back(self):
        self.destroy()
        DashboardApp(self.full_name, self.role, self.student_id).mainloop()

    
    
class ViewStatusWindow(ctk.CTk):
    def __init__(self, student_id, dashboard_window):
        super().__init__()
        self.student_id = student_id
        self.dashboard_window = dashboard_window
        self.title("Borrow Status")
        self.geometry("700x650")

        ctk.CTkLabel(self, text="Your Borrow Requests", font=ctk.CTkFont(size=18)).pack(pady=10)
        ctk.CTkButton(self, text="← Back", command=self.back_to_dashboard).pack(pady=10)

        try:
            conn = connect_db()
            cursor = conn.cursor()
            cursor.execute('''
                SELECT bk.title, br.date_borrowed, br.status, br.due_date
                FROM borrow_requests br
                JOIN books bk ON br.book_id = bk.book_id
                WHERE br.student_id = %s
                ORDER BY br.date_borrowed DESC
            ''', (self.student_id,))

            results = cursor.fetchall()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load status: {e}")
            return
        finally:
            cursor.close()
            conn.close()

        if not results:
            ctk.CTkLabel(self, text="No borrow requests found.").pack(pady=10)
            return
        
        scroll_frame = ctk.CTkScrollableFrame(self, width=680, height=500)
        scroll_frame.pack(pady=10, padx=10, fill="both")
        
        for title, borrow_date, status, due_date in results:
            row = ctk.CTkFrame(scroll_frame)
            row.pack(fill="x", pady=5, padx=10)
            ctk.CTkLabel(row, text=f"📖 {title}", anchor="w", width=200).pack(side="left", padx=5)
            ctk.CTkLabel(row, text=f"📅 Borrowed: {borrow_date}", anchor="w", width=180).pack(side="left", padx=5)
            ctk.CTkLabel(row, text=f"📆 Due: {due_date}", anchor="w", width=120).pack(side="left", padx=5)

            color = "green" if status == "approved" else "orange" if status == "pending" else "red"  
            ctk.CTkLabel(row, text=f"{status.capitalize()}", anchor="w", text_color=color).pack(side="left", padx=5)
    
        
    
    def back_to_dashboard(self):
        self.destroy()  # close this window
        self.dashboard_window.deiconify()  
    
    def view_status(self):
        self.destroy()  
        ViewStatusWindow(self.student_id).mainloop()
    
            

class EditCancelRequestWindow(ctk.CTk):
    def __init__(self, student_id, dashboard_window):
        super().__init__()
        self.student_id = student_id
        self.dashboard_window = dashboard_window  # <-- reference to parent dashboard

        self.title("Edit/Cancel Requests")
        self.geometry("600x400")

        ctk.CTkLabel(self, text="Your Borrow Requests", font=ctk.CTkFont(size=20)).pack(pady=20)

        self.requests_frame = ctk.CTkScrollableFrame(self, width=500, height=200)
        self.requests_frame.pack(pady=10)

        self.load_requests()

        # ✅ Back button
        ctk.CTkButton(self, text="← Back", command=self.back_to_dashboard).pack(pady=20)

    def load_requests(self):
        conn = connect_db()
        cursor = conn.cursor()
        
        # Join with the books table to get the book title
        cursor.execute("""
            SELECT br.request_id, b.title, br.date_borrowed 
            FROM borrow_requests br
            JOIN books b ON br.book_id = b.book_id
            WHERE br.student_id = %s AND br.status = 'Pending'
        """, (self.student_id,))

        
        requests = cursor.fetchall()
        cursor.close()
        conn.close()

        if not requests:
            ctk.CTkLabel(self.requests_frame, text="No requests found.").pack()
            return

        for req_id, title, borrow_date in requests:
            req_frame = ctk.CTkFrame(self.requests_frame)
            req_frame.pack(fill="x", padx=10, pady=5)

            ctk.CTkLabel(req_frame, text=f"{title} - {borrow_date}", anchor="w").pack(side="left", padx=10)
            ctk.CTkButton(req_frame, text="Cancel", fg_color="red", 
                        command=lambda rid=req_id: self.cancel_request(rid)).pack(side="right", padx=10)

    def cancel_request(self, request_id):
        confirm = messagebox.askyesno("Confirm", "Are you sure you want to cancel this request?")
        if not confirm:
            return

        try:
            conn = connect_db()
            cursor = conn.cursor()

            # Step 1: Get the book_id before deletion
            cursor.execute("SELECT book_id FROM borrow_requests WHERE request_id = %s", (request_id,))
            result = cursor.fetchone()

            if result:
                book_id = result[0]

                # Step 2: Restore available_copies
                cursor.execute("UPDATE books SET available_copies = available_copies + 1 WHERE book_id = %s", (book_id,))

            # Step 3: Delete the request
            cursor.execute("DELETE FROM borrow_requests WHERE request_id = %s", (request_id,))
            conn.commit()

            messagebox.showinfo("Cancelled", "Your borrow request has been cancelled.")
            for widget in self.requests_frame.winfo_children():
                widget.destroy()

            self.load_requests()

        except Exception as e:
            messagebox.showerror("Error", f"Failed to cancel request: {e}")
        finally:
            cursor.close()
            conn.close()


    def back_to_dashboard(self):
        self.destroy()  # close this window
        self.dashboard_window.deiconify()  # show the original dashboard


    
# --- Librarian Dashboard ---
class LibrarianProfileWindow(ctk.CTk):
    def __init__(self, user_id, dashboard_window):
        super().__init__()
        self.user_id = user_id
        self.dashboard_window = dashboard_window
        self.title("Librarian Profile")
        self.geometry("400x350")

        ctk.CTkLabel(self, text="Librarian Profile", font=ctk.CTkFont(size=20)).pack(pady=10)

        self.full_name_label = ctk.CTkLabel(self, text="")
        self.full_name_label.pack(pady=5)

        self.email_label = ctk.CTkLabel(self, text="")
        self.email_label.pack(pady=5)

        self.load_user_data()

        ctk.CTkButton(self, text="Edit Info", command=self.open_edit_info_window).pack(pady=10)
        ctk.CTkButton(self, text="Change Password", command=self.change_password).pack(pady=10)
        ctk.CTkButton(self, text="Back", command=self.go_back).pack(pady=10)

    def load_user_data(self):
        conn = connect_db()
        cursor = conn.cursor()
        cursor.execute("SELECT full_name, email FROM users WHERE student_id = %s", (self.user_id,))
        user = cursor.fetchone()
        cursor.close()
        conn.close()

        if user:
            self.full_name_label.configure(text=f"Full Name: {user[0]}")
            self.email_label.configure(text=f"Email: {user[1]}")

    def open_edit_info_window(self):
        EditLibrarianInfoWindow(self.user_id, self).mainloop()

    def change_password(self):
        ChangePasswordWindow(self.user_id)

    def go_back(self):
        self.destroy()
        self.dashboard_window.deiconify()
        

class EditLibrarianInfoWindow(ctk.CTk):
    def __init__(self, user_id, profile_window):
        super().__init__()
        self.user_id = user_id
        self.profile_window = profile_window
        self.title("Edit Info")
        self.geometry("400x300")

        ctk.CTkLabel(self, text="Edit Your Info", font=ctk.CTkFont(size=18)).pack(pady=10)

        # Fetch existing data
        conn = connect_db()
        cursor = conn.cursor()
        cursor.execute("SELECT full_name, email FROM users WHERE student_id = %s", (self.user_id,))
        result = cursor.fetchone()
        cursor.close()
        conn.close()

        full_name, email = result if result else ("", "")

        self.name_entry = ctk.CTkEntry(self, placeholder_text="Full Name")
        self.name_entry.insert(0, full_name)
        self.name_entry.pack(pady=10)

        self.email_entry = ctk.CTkEntry(self, placeholder_text="Email")
        self.email_entry.insert(0, email)
        self.email_entry.pack(pady=10)

        ctk.CTkButton(self, text="Save Changes", command=self.save_changes).pack(pady=20)
        ctk.CTkButton(self, text="Cancel", command=self.destroy).pack()

    def save_changes(self):
        new_name = self.name_entry.get().strip()
        new_email = self.email_entry.get().strip()

        if not new_name or not new_email:
            messagebox.showerror("Error", "All fields are required.")
            return

        conn = connect_db()
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE users SET full_name = %s, email = %s WHERE student_id = %s
        """, (new_name, new_email, self.user_id))
        conn.commit()
        cursor.close()
        conn.close()

        messagebox.showinfo("Success", "Information updated!")
        self.destroy()
        self.profile_window.load_user_data()



class AddBookWindow(ctk.CTk):
    def __init__(self, parent_window):
        super().__init__()
        self.image_path = None
        self.parent_window = parent_window
        self.title("Add New Book")
        self.geometry("400x400")
        self.build_ui()

    def build_ui(self):
        ctk.CTkLabel(self, text="Add New Book", font=ctk.CTkFont(size=20, weight="bold")).pack(pady=20)

        self.title_entry = ctk.CTkEntry(self, placeholder_text="Book Title", width=300)
        self.title_entry.pack(pady=10)

        self.author_entry = ctk.CTkEntry(self, placeholder_text="Author", width=300)
        self.author_entry.pack(pady=10)

        self.copies_entry = ctk.CTkEntry(self, placeholder_text="Number of Copies", width=300)
        self.copies_entry.pack(pady=10)

        self.image_label = ctk.CTkLabel(self, text="No image selected.")
        self.image_label.pack(pady=5)

        ctk.CTkButton(self, text="Select Book Image", command=self.select_image).pack(pady=5)
        ctk.CTkButton(self, text="Add Book", command=self.save_book).pack(pady=20)
        ctk.CTkButton(self, text="Cancel", command=self.destroy, fg_color="gray").pack()

    def select_image(self):
        file_path = filedialog.askopenfilename(filetypes=[("Image Files", "*.png *.jpg *.jpeg *.gif")])
        if file_path:
            save_dir = os.path.join(os.getcwd(), "book_images")
            os.makedirs(save_dir, exist_ok=True)

            filename = f"{uuid.uuid4()}{os.path.splitext(file_path)[1]}"
            rel_path = os.path.join("book_images", filename)

            # Convert to forward slashes for DB compatibility
            rel_path_clean = rel_path.replace("\\", "/")
            dest_path = os.path.join(os.getcwd(), rel_path)

            shutil.copy(file_path, dest_path)
            self.image_path = rel_path_clean
            self.image_label.configure(text=f"Selected: {filename}")

    def save_book(self):
        title = self.title_entry.get().strip()
        author = self.author_entry.get().strip()
        copies_text = self.copies_entry.get().strip()

        if not (title and author and copies_text):
            messagebox.showerror("Error", "All fields are required.")
            return

        try:
            total_copies = int(copies_text)
            if total_copies <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Copies must be a positive integer.")
            return

        conn = connect_db()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO books (title, author, available_copies, image_path)
                VALUES (%s, %s, %s, %s)
            """, (title, author, total_copies, self.image_path or ""))
            conn.commit()
            messagebox.showinfo("Success", f"Book '{title}' added successfully!")
            self.destroy()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add book: {e}")
        finally:
            cursor.close()
            conn.close()



        
class EditDeleteBookWindow(ctk.CTk):
    def __init__(self, librarian_window):
        super().__init__()
        self.librarian_window = librarian_window
        self.title("Edit/Delete Books")
        self.geometry("700x600")

        ctk.CTkLabel(self, text="Books List", font=ctk.CTkFont(size=20, weight="bold")).pack(pady=20)
        

        self.book_frame = ctk.CTkScrollableFrame(self, width=650, height=450)
        self.book_frame.pack()
        self.load_books()
        

    def load_books(self):
        for widget in self.book_frame.winfo_children():
            widget.destroy()
        
        conn = connect_db()
        cursor = conn.cursor()
        cursor.execute("SELECT book_id, title, author, available_copies FROM books")
        books = cursor.fetchall()
        conn.close()

        for book_id, title, author, available_copies in books:
            row = ctk.CTkFrame(self.book_frame)
            row.pack(fill="x", pady=5, padx=10)

            ctk.CTkLabel(row, text=f"{title} by {author} (Qty: {available_copies})", anchor="w").pack(side="left", padx=10)
            ctk.CTkButton(row, text="Edit", command=lambda bid=book_id: self.edit_book(bid)).pack(side="right", padx=5)
            ctk.CTkButton(row, text="Delete", fg_color="red", command=lambda bid=book_id: self.delete_book(bid)).pack(side="right", padx=5)
        
        ctk.CTkButton(self, text="← Back", command=self.go_back).pack(pady=15)    
        
    
    def go_back(self):
        self.destroy()
        self.librarian_window.deiconify()
        
    def edit_book(self, book_id):
        EditBookForm(book_id, self)

    def delete_book(self, book_id):
        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this book?"):
            conn = connect_db()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM books WHERE book_id = %s", (book_id,))
            conn.commit()
            conn.close()
            messagebox.showinfo("Deleted", "Book deleted successfully.")
            self.load_books()

class EditBookForm(ctk.CTkToplevel):
    def __init__(self, book_id, parent_window):
        super().__init__()
        self.book_id = book_id
        self.parent_window = parent_window
        self.title("Edit Book")
        self.geometry("400x350")
        self.grab_set()

        conn = connect_db()
        cursor = conn.cursor()
        cursor.execute("SELECT title, author, available_copies FROM books WHERE book_id = %s", (book_id,))
        book = cursor.fetchone()
        conn.close()

        self.title_entry = ctk.CTkEntry(self, placeholder_text="Title")
        self.title_entry.insert(0, book[0])
        self.title_entry.pack(pady=10)

        self.author_entry = ctk.CTkEntry(self, placeholder_text="Author")
        self.author_entry.insert(0, book[1])
        self.author_entry.pack(pady=10)

        self.available_copies_entry = ctk.CTkEntry(self, placeholder_text="Quantity")
        self.available_copies_entry.insert(0, str(book[2]))
        self.available_copies_entry.pack(pady=10)

        ctk.CTkButton(self, text="Save Changes", command=self.save_changes).pack(pady=20)

    def save_changes(self):
        title = self.title_entry.get().strip()
        author = self.author_entry.get().strip()
        try:
            available_copies = int(self.available_copies_entry.get().strip())
        except ValueError:
            messagebox.showerror("Invalid Input", "Quantity must be an integer.")
            return

        if not title or not author:
            messagebox.showerror("Error", "All fields are required.")
            return

        conn = connect_db()
        cursor = conn.cursor()
        cursor.execute("UPDATE books SET title = %s, author = %s, available_copies = %s WHERE book_id = %s",
               (title, author, available_copies, self.book_id))

        conn.commit()
        conn.close()
        messagebox.showinfo("Success", "Book updated successfully.")
        self.destroy()
        self.parent_window.load_books()
        
        
class ManageRequestsWindow(ctk.CTk):
    def __init__(self, librarian_id, librarian_window):
        super().__init__()
        self.librarian_id = librarian_id  # ✅ Save the ID of the librarian
        self.librarian_window = librarian_window
        self.title("Approve/Reject Requests")
        self.geometry("1000x500")

        ctk.CTkLabel(self, text="Pending Borrow Requests", font=ctk.CTkFont(size=20)).pack(pady=10)
        self.requests_frame = ctk.CTkScrollableFrame(self, width=800, height=300)
        self.requests_frame.pack(pady=10)

        ctk.CTkButton(self, text="← Back", command=self.go_back).pack(pady=10)

        self.load_requests()

    def load_requests(self):
        for widget in self.requests_frame.winfo_children():
            widget.destroy()

        try:
            conn = connect_db()
            cursor = conn.cursor()
            cursor.execute('''
                SELECT br.request_id, s.full_name, s.student_id, b.title, br.date_borrowed
                FROM borrow_requests br
                JOIN users s ON br.student_id = s.student_id
                JOIN books b ON br.book_id = b.book_id
                WHERE br.status = 'pending'
                ORDER BY br.date_borrowed ASC
            ''')
            requests = cursor.fetchall()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load requests: {e}")
            return
        finally:
            cursor.close()
            conn.close()

        if not requests:
            ctk.CTkLabel(self.requests_frame, text="No pending requests.").pack(pady=10)
            return

        for req_id, full_name, student_id, title, date_borrowed in requests:
            frame = ctk.CTkFrame(self.requests_frame)
            frame.pack(fill="x", padx=10, pady=5)

            ctk.CTkLabel(frame, text=f"{full_name} ({student_id}) requested: {title} on {date_borrowed}", anchor="w", width=400).pack(side="left", padx=10)
            ctk.CTkButton(frame, text="Approve", fg_color="green", command=lambda r=req_id: self.update_status(r, "approved")).pack(side="left", padx=5)
            ctk.CTkButton(frame, text="Reject", fg_color="red", command=lambda r=req_id: self.update_status(r, "rejected")).pack(side="left", padx=5)

    def update_status(self, request_id, new_status):
        try:
            conn = connect_db()
            cursor = conn.cursor()

            if new_status == "rejected":
                # Step 1: Get the book_id
                cursor.execute("SELECT book_id FROM borrow_requests WHERE request_id = %s", (request_id,))
                result = cursor.fetchone()
                if result:
                    book_id = result[0]
                    # Step 2: Restore available_copies
                    cursor.execute("UPDATE books SET available_copies = available_copies + 1 WHERE book_id = %s", (book_id,))
            
            # Step 3: Update status and approved_by
            cursor.execute("""
                UPDATE borrow_requests
                SET status = %s, approved_by = %s
                WHERE request_id = %s
            """, (new_status, self.librarian_id, request_id))
            
            conn.commit()
            messagebox.showinfo("Success", f"Request {new_status}.")
            self.load_requests()

        except Exception as e:
            messagebox.showerror("Error", f"Failed to update status: {e}")
        finally:
            cursor.close()
            conn.close()

    def go_back(self):
        self.after(100, self.destroy)
        self.librarian_window.deiconify()

        

class BorrowedBooksWindow(ctk.CTk):
    def __init__(self, dashboard_window):
        super().__init__()
        self.dashboard_window = dashboard_window
        self.title("Borrowed Books")
        self.geometry("1100x650")

        ctk.CTkLabel(self, text="Borrowed Books List", font=ctk.CTkFont(size=20)).pack(pady=10)


        self.load_borrowed_books()

        ctk.CTkButton(self, text="← Back", command=self.go_back).pack(pady=10)

    def load_borrowed_books(self):
        conn = connect_db()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                SELECT 
                    r.request_id,
                    b.book_id,
                    b.title, 
                    u.full_name, 
                    r.date_borrowed, 
                    r.due_date,
                    r.status
                FROM borrow_requests r
                JOIN books b ON r.book_id = b.book_id
                JOIN users u ON r.student_id = u.student_id
                ORDER BY r.date_borrowed DESC
            """)
            records = cursor.fetchall()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load borrowed books: {e}")
            return
        finally:
            cursor.close()
            conn.close()

        # Clear and rebuild scroll frame
        scroll_frame = ctk.CTkScrollableFrame(self, width=1000, height=500)
        scroll_frame.pack(pady=10, padx=10, fill="both")

        if not records:
            ctk.CTkLabel(scroll_frame, text="No borrow records found.").pack()
            return

        for request_id, book_id, title, student_name, borrow_date, due_date, status in records:
            row = ctk.CTkFrame(scroll_frame)
            row.pack(fill="x", pady=5, padx=10)

            ctk.CTkLabel(row, text=f"📚 {title}", anchor="w", width=200).pack(side="left", padx=5)
            ctk.CTkLabel(row, text=f"👤 {student_name}", anchor="w", width=180).pack(side="left", padx=5)
            ctk.CTkLabel(row, text=f"📅 {borrow_date}", anchor="w", width=160).pack(side="left", padx=5)
            ctk.CTkLabel(row, text=f"📅 Due: {due_date}", anchor="w", width=160).pack(side="left", padx=5)
            ctk.CTkLabel(row, text=f"🟡 Status: {status}", anchor="w", width=120).pack(side="left", padx=5)

            # ✅ Add return button only if book is still borrowed (approved)
            if status == "approved":
                ctk.CTkButton(
                    row, text="Return", fg_color="green",
                    command=lambda rid=request_id, bid=book_id: self.return_book(rid, bid)
                ).pack(side="right", padx=5)
    def return_book(self, request_id, book_id):
        confirm = messagebox.askyesno("Confirm", "Mark this book as returned?")
        if not confirm:
            return

        try:
            conn = connect_db()
            cursor = conn.cursor()

            # 1. Update request status + date returned
            cursor.execute("""
                UPDATE borrow_requests
                SET status = 'returned', date_returned = CURDATE()
                WHERE request_id = %s
            """, (request_id,))

            # 2. Increase available_copies
            cursor.execute("""
                UPDATE books
                SET available_copies = available_copies + 1
                WHERE book_id = %s
            """, (book_id,))

            conn.commit()
            messagebox.showinfo("Success", "Book has been marked as returned.")
            self.destroy()
            BorrowedBooksWindow(self.dashboard_window).mainloop()  # Refresh
        except Exception as e:
            messagebox.showerror("Error", f"Failed to return book: {e}")
        finally:
            cursor.close()
        conn.close()

                
            
    def go_back(self):
        self.destroy()
        self.dashboard_window.deiconify()



# --- Start the App with Login First ---
if __name__ == "__main__":
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")
    LoginApp().mainloop()
