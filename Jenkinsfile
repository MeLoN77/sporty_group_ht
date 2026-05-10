pipeline {
    agent any

    stages {
        stage('Did Roman get the offer?') {
            steps {
                script {
                    echo 'Checking offer status...'
                    def gotOffer = false

                    if (!gotOffer) {
                        error('No offer received. CI pipeline suspended indefinitely. Sporty Group, the ball is in your court.')
                    }
                }
            }
        }

        stage('Install') {
            steps {
                sh 'pip install -r requirements.txt'
            }
        }

        stage('SCA') {
            steps {
                sh 'python project_scripts/run_sca.py'
            }
        }

        stage('Test') {
            steps {
                sh 'pytest'
            }
        }

        stage('Report') {
            steps {
                sh 'allure generate reports/allure-results -o reports/allure-report --clean'
            }
        }
    }

    post {
        failure {
            echo 'Pipeline failed. Probably because Roman did not get the offer. Fix that first.'
        }
        success {
            echo 'Offer accepted. Pipeline green. Everyone wins.'
        }
    }
}