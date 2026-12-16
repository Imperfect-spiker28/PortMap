pipeline {
  agent any
  stages {
    stage('PortMap') {
      steps { sh 'pip install -e . pytest && pytest -q' }
    }
  }
}
