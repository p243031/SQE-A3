# Campus Records — SQE Assignment Application

A small Flask + SQLite student-record web application prepared for the SE3002 Software Quality Engineering assignment.

## Features
- User registration, login and logout
- Add, view, search, update and delete student records
- REST API supporting GET, POST, PUT and DELETE
- SQLite database created automatically

## Run on Ubuntu
```bash
sudo apt update
sudo apt install python3 python3-venv -y
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000 and register an account.

## API endpoints
| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/students` | List students |
| GET | `/api/students/1` | Get one student |
| POST | `/api/students` | Create student |
| PUT | `/api/students/1` | Update student |
| DELETE | `/api/students/1` | Delete student |

Example JSON body:
```json
{"reg_no":"24P-3001","name":"Ali Khan","email":"ali@example.com","department":"Computer Science"}
```
The API endpoints are intentionally available without login to make Postman and JMeter exercises straightforward. Use only on localhost for this assignment.

## Testing assets
- `selenium-js/`: Selenium WebDriver JavaScript examples
- `postman/`: importable Postman collection
- `jmeter/`: JMeter test plan for GET `/api/students`
- `tests/`: basic Flask API tests

## Selenium setup
```bash
cd selenium-js
npm install
npm test
```
Start the Flask app in another terminal first. Selenium requires Google Chrome or Chromium installed.

## JMeter
Open `jmeter/student_api_load_test.jmx` in Apache JMeter. The plan includes a Thread Group configured for 5 users. Duplicate the Thread Group and set the second group to 20 users for the assignment's comparison, or change the user count between runs while keeping other settings identical. Run only against the locally running app.
