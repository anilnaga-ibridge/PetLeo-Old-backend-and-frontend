<!-- <template>
    <div class="otp-verification">
      <h2>OTP Verification</h2>
      <p>Please enter the OTP sent to your email or phone number.</p>
  
      <div class="otp-inputs">
<input 
          v-for="(digit, index) in otpArray"
          :key="index"
          type="text"
          maxlength="1"
          v-model="otpArray[index]"
          @input="moveToNext(index, $event)"
          @keydown.backspace.prevent="handleBackspace(index, $event)"
        />
      </div>
  
      <button @click="verifyOTP">Verify</button>
  
      <p v-if="error" class="error">{{ error }}</p>
      <p v-if="success" class="success">{{ success }}</p>
  
      <button v-if="!resendDisabled" @click="resendOTP">Resend OTP</button>
      <p v-else>Resend available in {{ resendCountdown }} seconds</p>
    </div>
  </template>
  
  <script>
  export default {
    data() {
      return {
        otpArray: Array(6).fill(''),
        error: '',
        success: '',
        resendDisabled: true,
        resendCountdown: 30,
        countdownTimer: null,
      };
    },
    mounted() {
      this.startResendTimer();
    },
    methods: {
      moveToNext(index, event) {
        if (event.target.value && index < this.otpArray.length - 1) {
          this.$refs[`otpInput${index + 1}`][0].focus();
        }
      },
      handleBackspace(index, event) {
        if (!this.otpArray[index] && index > 0) {
          this.$refs[`otpInput${index - 1}`][0].focus();
        }
      },
      verifyOTP() {
        const otp = this.otpArray.join('');
        if (otp.length !== 6 || !/\d{6}/.test(otp)) {
          this.error = 'Please enter a valid 6-digit OTP.';
          this.success = '';
          return;
        }
  
        // Simulate API verification
        setTimeout(() => {
          if (otp === '123456') { // Replace with real verification logic
            this.success = 'OTP verified successfully!';
            this.error = '';
          } else {
            this.error = 'Invalid OTP. Please try again.';
            this.success = '';
          }
        }, 500);
      },
      resendOTP() {
        this.resendDisabled = true;
        this.resendCountdown = 30;
        this.startResendTimer();
        // Simulate OTP resend API call
        alert('OTP resent. Please check your email or phone.');
      },
      startResendTimer() {
        clearInterval(this.countdownTimer);
        this.countdownTimer = setInterval(() => {
          if (this.resendCountdown > 0) {
            this.resendCountdown -= 1;
          } else {
            this.resendDisabled = false;
            clearInterval(this.countdownTimer);
          }
        }, 1000);
      },
    },
  };
  </script>
  
  <style scoped>
  .otp-verification {
    text-align: center;
    padding: 20px;
  }
  
  .otp-inputs input {
    width: 40px;
    height: 40px;
    margin: 0 5px;
    font-size: 1.5em;
    text-align: center;
    background-color: None;
    border: solid black 0.1rem;
  }
  
  button {
    margin-top: 10px;
  }
  
  .error {
    color: red;
  }
  
  .success {
    color: green;
  }
  </style>
   -->

   <template>
    <div class="otp-verification">
      <h2>OTP Verification</h2>
      <p>Please enter the OTP sent to your email or phone number.</p>
  
      <div class="otp-inputs">
        <input 
          v-for="(digit, index) in otpArray"
          :key="index"
          type="text"
          maxlength="1"
          v-model="otpArray[index]"
          @input="moveToNext(index, $event)"
          @keydown="handleKeydown(index, $event)"
        />
      </div>
  
      <button @click="verifyOTP">Verify</button>
  
      <p v-if="error" class="error">{{ error }}</p>
      <p v-if="success" class="success">{{ success }}</p>
  
      <button v-if="!resendDisabled" @click="resendOTP">Resend OTP</button>
      <p v-else>Resend available in {{ resendCountdown }} seconds</p>
    </div>
  </template>
  
  <script>
  import { ref, onMounted } from 'vue';
  
  export default {
    setup() {
      const otpArray = ref(Array(6).fill(''));
      const error = ref('');
      const success = ref('');
      const resendDisabled = ref(true);
      const resendCountdown = ref(30);
      let countdownTimer = null;
  
      const moveToNext = (index, event) => {
        if (event.target.value && index < otpArray.value.length - 1) {
          const nextInput = event.target.nextElementSibling;
          if (nextInput) nextInput.focus();
        }
      };
  
      const handleKeydown = (index, event) => {
        if (event.key === 'Backspace') {
          if (!otpArray.value[index] && index > 0) {
            const prevInput = event.target.previousElementSibling;
            if (prevInput) prevInput.focus();
          }
          otpArray.value[index] = '';
        }
      };
  
      const verifyOTP = () => {
        const otp = otpArray.value.join('');
        if (otp.length !== 6 || !/\d{6}/.test(otp)) {
          error.value = 'Please enter a valid 6-digit OTP.';
          success.value = '';
          return;
        }
  
        // Simulate API verification
        setTimeout(() => {
          if (otp === '123456') { // Replace with real verification logic
            success.value = 'OTP verified successfully!';
            error.value = '';
          } else {
            error.value = 'Invalid OTP. Please try again.';
            success.value = '';
          }
        }, 500);
      };
  
      const resendOTP = () => {
        resendDisabled.value = true;
        resendCountdown.value = 30;
        startResendTimer();
        alert('OTP resent. Please check your email or phone.');
      };
  
      const startResendTimer = () => {
        clearInterval(countdownTimer);
        countdownTimer = setInterval(() => {
          if (resendCountdown.value > 0) {
            resendCountdown.value -= 1;
          } else {
            resendDisabled.value = false;
            clearInterval(countdownTimer);
          }
        }, 1000);
      };
  
      onMounted(() => {
        startResendTimer();
      });
  
      return {
        otpArray,
        error,
        success,
        resendDisabled,
        resendCountdown,
        moveToNext,
        handleKeydown,
        verifyOTP,
        resendOTP
      };
    }
  };
  </script>
  
  <style scoped>
  .otp-verification {
    text-align: center;
    padding: 20px;
  }
  
  .otp-inputs input {
    width: 40px;
    height: 40px;
    margin: 0 5px;
    font-size: 1.5em;
    text-align: center;
    background-color: None;
    border: solid black 0.1rem;
  }
  
  button {
    margin-top: 10px;
  }
  
  .error {
    color: red;
  }
  
  .success {
    color: green;
  }
  </style>
  