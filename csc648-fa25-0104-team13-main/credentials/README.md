# Credentials Folder

## The purpose of this folder is to store all credentials needed to log into your server and databases. This is important for many reasons. But the two most important reasons is
    1. Grading , servers and databases will be logged into to check code and functionality of application. Not changes will be unless directed and coordinated with the team.
    2. Help. If a class TA or class CTO needs to help a team with an issue, this folder will help facilitate this giving the TA or CTO all needed info AND instructions for logging into your team's server. 


# Below is a list of items required. Missing items will causes points to be deducted from multiple milestone submissions.

1. Server URL or IP: http://gatorxchange.duckdns.org/
2. SSH username: ubuntu
3. SSH password or key
    <br> If a ssh key is used please upload the key to the credentials folder.
   "sql-key"
5. Database URL or IP and port used: 18.118.227.156
    <br><strong> NOTE THIS DOES NOT MEAN YOUR DATABASE NEEDS A PUBLIC FACING PORT.</strong> But knowing the IP and port number will help with SSH tunneling into the database. The default port is more than sufficient for this class.
6. Database username: 3306
7. Database password: Sfsu@1234
8. Database name (basically the name that contains all your tables): team_13_db
9. Instructions on how to use the above information.

# Most important things to Remember
## These values need to kept update to date throughout the semester. <br>
## <strong>Failure to do so will result it points be deducted from milestone submissions.</strong><br>
## You may store the most of the above in this README.md file. DO NOT Store the SSH key or any keys in this README.md file.

# How to connect to instance:
1. Download "ceo-key"
2. Instance must be running from AWS Instance console.
3. In local machine terminal, run "ssh -i "~/path-to-key/ceo-key.pem" ec2-18-118-227-156.us-east-2.compute.amazonaws.com"
4. Check if Gunicorn is runnning: "sudo systemctl status gunicorn"
5. Check if Nginx is running: "sudo systemctl status nginx"
6. Check if MySQL is running: "sudo systemctl status mysql"
7. Go to http://gatorxchange.duckdns.org/

# How to connect to database:
1. Ensure instance is running from AWS Instance console
2. Open MySQL Workbench.
3. Enter database information:
Server URL or IP: http://gatorxchange.duckdns.org/
SSH username: ubuntu
SSH password or key: "sql-key" (download)
Database URL or IP and port used: 18.118.227.156
Database username: 3306
Database password: Sfsu@1234
Database name: team_13_db
