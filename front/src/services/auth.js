import axios from "axios"

const register = async (username, email, password1, password2) => {
  try {
    const response = await axios.post('/api/auth/register/', {
      username: username.value,
      email: email.value,
      password1: password1.value,
      password2: password2.value,
    })

    if (response.status === 201) {
    } else if (response.status === 200) {
    }

    const { user_data } = response.data

    localStorage.setItem('user_data', JSON.stringify(user_data))

    return response
  } catch (error) {
    console.error('Error during registration:', error)
    if (error.response) {
      console.log('Error Status:', error.response.status)
    }
    throw error
  }
}

const changePassword = async (email, password) => {
  try {
    const response = await axios.post('/api/auth/reset-password/', {
      email: email,
      newPassword: password,
      
    })
    
    if (response.status === 200) {
      console.log('Password change successful')
      
      return response
    } else {
      console.log('Unexpected response status', response.status)
      
      return null
    }
  } catch (error) {
    console.error('Error changing password:', error)
    if (error.response) {
      console.log('Error status:', error.response.status)
    }
    
    return error
  }
}


export default { changePassword, register }