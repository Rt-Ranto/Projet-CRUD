#importons les modules nécessaires 

import sys

import mysql.connector
from PyQt6.QtWidgets import QWidget, QApplication, QMessageBox, QPushButton, QTableWidgetItem
from PyQt6.QtGui import QIntValidator

#importons le UI depuis le fichier separé et la connection avec la bd
from main_ui import Ui_Form


#creation du fenetre principale
class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        #initialisation de l'interface
        
        self.ui = Ui_Form()
        self.ui.setupUi(self)


        self.studentID = self.ui.lineEdit
        #restrict studentID to Integer
        self.studentID.setValidator(QIntValidator())
        self.f_name = self.ui.lineEdit_2
        self.l_name = self.ui.lineEdit_3
        self.state = self.ui.comboBox
        self.city = self.ui.comboBox_2
        self.email_address = self.ui.lineEdit_4

        self.add = self.ui.add_bt
        self.updt = self.ui.upd_bt
        self.select = self.ui.sel_bt
        self.srch = self.ui.sea_bt
        self.dele = self.ui.del_bt
        self.clea = self.ui.clea_bt

        self.res_table = self.ui.tableWidget
        self.res_table.setSortingEnabled(True)
        self.button_list = self.ui.function_frame.findChildren(QPushButton)

        self.add.clicked.connect(self.add_inf)
        self.clea.clicked.connect(self.clear_info)
        self.srch.clicked.connect(self.search_inf)
        self.dele.clicked.connect(self.delete_inf)
        self.updt.clicked.connect(self.update_inf)
        self.select.clicked.connect(self.select_info)
        self._host = "localhost"
        self._port = 3306
        self._user = "root"
        # self._pswd = "lodafi"
        self._db = "db_info_2"
        self.conn = None
        self.cur = None

        self.update_state_city()
        self.show_all_data()

    def connect_db(self):
        
        self.conn = mysql.connector.connect(
            host = self._host,
            port = self._port,
            user = self._user,
            # passwd = self._pswd,
            db = self._db
        )

        self.cur = self.conn.cursor(dictionary="True")

    def query(self, sql):
        self.connect_db()
        self.cur.execute(sql)
        self.conn.commit()

    def query2(self, sql):
        self.connect_db()
        self.cur.execute(sql)
        result = self.cur.fetchall()
        return result

    def add_info(self, stID, f_name, l_name, state, city, email_address):
        
        f_name = f_name.capitalize()
        l_name = l_name.capitalize()
        state  = state.capitalize()
        city   = city.capitalize()
        try:
            sql = f"""INSERT INTO student_info(studentID,firstname,lastname,State,city,email_address)
                        VALUES ({stID},"{f_name}","{l_name}","{state}","{city}","{email_address}")"""

            self.query(sql)
        except Exception as e:
            self.conn.rollback()
            print(e)
            return e
        finally:
            self.conn.close()
    
    def update_info(self, stID, f_name, l_name, state, city, email_address):

        #creant le query sql pour mettre à jour le bd
        sql = f"""UPDATE student_info SET firstname='{f_name}', lastname='{l_name}', State='{state}', city='{city}', email_address='{email_address}'
                    WHERE studentID = '{stID}';"""
        self.query(sql)

    def delete_info(self, stID):
        sql = f"DELETE FROM student_info WHERE studentID = {stID}"
        self.query(sql)
        
    def search_info(self, stID=None, f_name=None, l_name=None, state=None, city=None, email_address=None):

        condition = ""

        if stID:
            condition += f"studentID LIKE '%{stID}%'"

        if f_name and not stID:
            condition += f"firstname LIKE '%{f_name}%'"

        elif l_name and not stID:
            condition += f"lastname LIKE '%{l_name}%'"
    
        elif email_address:
            if email_address != "@gmail.com":
                if condition:
                    condition += f"and email_address LIKE '%{email_address}%'"
                else:
                    condition += f"email_address LIKE '%{email_address}%'"
    
        elif stID and f_name and l_name and state and city and email_address:
            condition += f"studentID = '{stID}', firstname='{f_name}', lastname='{l_name}', State='{state}', city='{city}'"

        if condition:
            sql = f"SELECT * FROM student_info WHERE {condition}"
        else:
            sql = f"SELECT * FROM student_info"
        
        resultat = self.query2(sql)
        return resultat
    
    def get_all_states(self):
        sql = "SELECT State FROM student_info GROUP BY State"
        resultat = self.query2(sql)
        return resultat
    
    def get_all_cities(self):
        sql = "SELECT city FROM student_info GROUP BY city"
        resultat = self.query2(sql)
        return resultat

    def disable_button(self):
       # Disable all the button
       for button in self.button_list:
           button.setDisabled(True)

    def enable_button(self):
       # Enable all the button
       for button in self.button_list:
           button.setDisabled(False)


    def get_student_info(self):
        #fonction pour obtenir les informations depuis le formulaire
        student_id = self.studentID.text().strip()
        first_name = self.f_name.text().strip()
        last_name = self.l_name.text().strip()
        email_address = self.email_address.text().strip()
        state = self.state.currentText().strip()
        city = self.city.currentText().strip()
        student_info = {
            "studentID": student_id,
            "firstname": first_name,
            "lastname" : last_name,
            "email_address": email_address,
            "state" : state,
            "city" : city,
        }
        return student_info
    
        
    def check_student_id(self, student_id):
        #fonction pour verifier si l'ID exist deja
        result = self.search_info(stID=student_id)
        return result
    
    def add_inf(self):
        self.disable_button()

        student_info = self.get_student_info() 
        if student_info["studentID"] and student_info["firstname"] and student_info["lastname"]:
            chcked = self.check_student_id(student_id=int(student_info["studentID"]))
            if chcked:
                QMessageBox.information(self,"Warning", "Enter a new studentID", QMessageBox.StandardButton.Ok)
                self.enable_button()
                return
            if student_info["email_address"] == "@gmail.com":
                QMessageBox.information(self,"Warning","Please Enter an email_address.",QMessageBox.StandardButton.Ok)
            else:
                add_result = self.add_info(stID=student_info["studentID"],
                                         f_name=student_info["firstname"],
                                         l_name=student_info["lastname"],
                                         state=student_info["state"],
                                         city=student_info["city"],
                                         email_address=student_info["email_address"])
                if add_result:
                    QMessageBox.information(self,"Warning",f"Add fail:{add_result}, please try again.", QMessageBox.StandardButton.Ok)
            
            

        else:
            QMessageBox.information(self,"Warning","Please fill all blancks", QMessageBox.StandardButton.Ok)     

        self.show_all_data()
        self.state.setCurrentText(student_info["state"])
        self.city.setCurrentText(student_info["city"])
        # self.search_info()
        self.enable_button()
        
        
        

    def show_all_data(self):
        sql = "SELECT * FROM student_info"
        result = self.query2(sql)
        self.email_address.setText("@gmail.com")
        self.update_state_city()
        self.show_data(result)
        
    def show_data(self, result):
       # function to populate the table with student information
       if result:
           self.res_table.setRowCount(0)
           self.res_table.setRowCount(len(result))
           for row, info in enumerate(result):
               info_list = [
                   info[0],
                   info[1],
                   info[2],
                   info[3],
                   info[4],
                   info[5]
               ]
               for column, item in enumerate(info_list):
                   cell_item = QTableWidgetItem(str(item))
                   self.res_table.setItem(row, column, cell_item)
       else:
           self.res_table.setRowCount(0)
           return
       

    def search_inf(self):
        # self.update_state_city()
        student_info = self.get_student_info()  
        student_result = self.search_info(stID=student_info["studentID"],
                                         f_name=student_info["firstname"],
                                         l_name=student_info["lastname"],
                                         state=student_info["state"],
                                         city=student_info["city"],
                                         email_address=student_info["email_address"])
        self.show_data(student_result)
   
     
    def update_state_city(self):
        #function to populate the state and city dropdowns
        global state_list,city_list
        state_result = self.get_all_states()
        city_result = self.get_all_cities()


        self.state.clear()
        self.city.clear()

        state_list =[""]
        for item in state_result:
            for v in item:
                if v != "":
                    state_list.append(v)
                    

        city_list =[""]
        for item in city_result:
            for v in item:
                if v != "":
                    city_list.append(v)

        state_list.remove("")
        city_list.remove("")
        if len(state_list) > 1:
            self.state.addItems(state_list)

        if len(city_list) > 1:
            self.city.addItems(city_list)
        
        
        

        

    def update_inf(self):
        #function to update student information
        new_student_info = self.get_student_info() 
        if new_student_info["studentID"]:
            update_result = self.update_info(stID=new_student_info["studentID"],
                                         f_name=new_student_info["firstname"],
                                         l_name=new_student_info["lastname"],
                                         state=new_student_info["state"],
                                         city=new_student_info["city"],
                                         email_address=new_student_info["email_address"]) 
            if update_result:
                QMessageBox.information(self,"Warning", f"fail to update the information, please try again", QMessageBox.StandardButton.Ok) 
            else:
                self.search_info()
        else:
            QMessageBox.information(self, "Warning", "Please select one student to update.") 
        self.show_all_data()
    
    def select_info(self):
        #function to select and populate student inforamtion in the form

        select_row = self.res_table.currentRow()
        if select_row != -1:
            self.studentID.setEnabled(False)
            student_id = self.res_table.item(select_row, 0).text().strip()
            first_name = self.res_table.item(select_row, 1).text().strip()
            last_name = self.res_table.item(select_row, 2).text().strip()
            state = self.res_table.item(select_row, 3).text().strip()
            city = self.res_table.item(select_row, 4).text().strip()
            email_address = self.res_table.item(select_row, 5).text().strip()

            self.studentID.setText(student_id)
            self.f_name.setText(first_name)
            self.l_name.setText(last_name)
            self.state.setCurrentText(state)
            self.city.setCurrentText(city)
            self.email_address.setText(email_address)
        else:
            QMessageBox.information(self, "Warning", "Please select one student information",
                                    QMessageBox.StandardButton.Ok)
            

    
    def clear_info(self):
        #  self.update_state_city()
         self.studentID.clear()
         self.studentID.setEnabled(True)
         self.f_name.clear()
         self.l_name.clear()
         self.email_address.clear()
         self.show_all_data()
         x = state_list[0]
         y = city_list[0]
         self.state.setCurrentText(x)
         self.city.setCurrentText(y)
         

    def delete_inf(self):
        #function to delete student information
        select_row = self.res_table.currentRow()
        if select_row != -1:
            select_option = QMessageBox.warning(self,"Wargning", " Are you sure to delete it ?",
                                                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            if select_option == QMessageBox.StandardButton.Yes:
                student_id = self.res_table.item(select_row, 0).text().strip()
                delete_result = self.delete_info(stID=student_id)
                if not delete_result:
                    self.search_info()
                else:
                    QMessageBox.information(self, "Warning", f"Fail to delete the inforamtion:{delete_result} please try Again.",
                                            QMessageBox.StandardButton.Ok) 
                    
        else:
            QMessageBox.information(self, "Warning", "Please select student to delete.",
                                            QMessageBox.StandardButton.Ok) 
 
        self.show_all_data()


#lancer l'app
if __name__ == "__main__":
    
    app = QApplication(sys.argv)

    window = MainWindow()
    window.show()

    sys.exit(app.exec())