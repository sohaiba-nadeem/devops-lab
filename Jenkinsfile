pipeline {
    agent any

    options {
        timestamps()
    }

    triggers {
        // Har 1 minute mein GitHub check karega, naya commit ho to build chalayega
        pollSCM('* * * * *')
    }

    environment {
        COMPOSE_PROJECT_NAME = 'devops_lab'
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Build Images') {
            steps {
                sh 'docker compose build'
            }
        }

        stage('Deploy Containers') {
            steps {
                sh 'docker compose down || true'
                sh 'docker compose up -d'
                sh 'sleep 20'
                sh 'docker compose ps'
            }
        }

        stage('Test') {
            steps {
                sh '''docker compose exec -T api python -c "import urllib.request;print(urllib.request.urlopen('http://localhost:5000/api/health').read().decode())"'''
                sh 'docker compose exec -T web wget -qO- http://localhost/api/health'
            }
        }
    }

    post {
        success {
            echo 'BUILD SUCCESS - App chal rahi hai: http://localhost:8081'
        }
        failure {
            sh 'docker compose logs --tail=50 || true'
        }
    }
}
