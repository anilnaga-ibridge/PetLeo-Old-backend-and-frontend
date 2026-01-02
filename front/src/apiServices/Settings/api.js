import appConfig from "@/services/appConfig";
import axios from "@axios";

// Get token from storage
let accessToken;

const rawToken = localStorage.getItem('accessToken');

if (!rawToken) {
    throw new Error('No access token found');
}

// Parse token (handle cases where it's stored as JSON string)
try {
    accessToken = JSON.parse(rawToken);

} catch (e) {
    accessToken = rawToken; // If it's not JSON, use directly
}


export const AddPetDaycareAmount = async (data) => {
  try {
    const response = await axios.post(
      `/api/auth/Settings/DaycareBookingConfig/add/`,
      data,
      {
        headers: {
          'Authorization': `Bearer ${accessToken}`,
          'Content-Type': 'application/json'
        }
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

export const UpdatePetDaycareAmount = async () => {
  try {
    const response = await axios.post(
      `/api/auth/Settings/DaycareBookingConfig/update/`, {},
      {
        headers: {
          'Authorization': `Bearer ${accessToken}`,
          'Content-Type': 'application/json'
        }
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

export const AddBoardingAmount = async () => {
  try {
    const response = await axios.post(
      `/api/auth/Settings/BoardingBookingConfig/add/`, {},
      {
        headers: {
          'Authorization': `Bearer ${accessToken}`,
          'Content-Type': 'application/json'
        }
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

export const UpdateBoardingAmount = async () => {
  try {
    const response = await axios.post(
      `/api/auth/Settings/BoardingBookingConfig/update/`, {},
      {
        headers: {
          // Authorization: `Bearer ${accessToken}`,
          'Content-Type': 'application/json'
        }
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

export const AddNewCommission = async (userId) => {
  try {
    const response = await axios.post(
      `/api/auth/Settings/Commission/add/?userId=${
        userId ?? appConfig.USER_ID
      }`,
      data,
      {
        headers: {
          'Authorization': `Bearer ${accessToken}`,
          'Content-Type': 'application/json'
        }
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

export const UpdateCommission = async (userId) => {
  try {
    const response = await axios.post(
      `/api/auth/Settings/Commission/update/?pk=${pk}&userId=${
        userId ?? appConfig.USER_ID
      }`, {},
      {
        headers: {
          'Authorization': `Bearer ${accessToken}`,
          'Content-Type': 'application/json'
        }
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

export const DeleteCommission = async (userId) => {
  try {
    const response = await axios.post(
      `/api/auth/Settings/Commission/delete/?pk=${pk}&user=${
        userId ?? appConfig.USER_ID
      }`, {},
      {
        headers: {
          'Authorization': `Bearer ${accessToken}`,
          'Content-Type': 'application/json'
        }
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

export const FetchAllCommissions = async (userId) => {
  if (appConfig.user_role === 'superAdmin') {
        userId = appConfig.USER_ID
      }
  try {
    const response = await axios.post(
      
      `/api/auth/Settings/Commission/fetchAll/?userId=${
        userId ?? appConfig.USER_ID
      }`, {},
      {
        headers: {
          'Authorization': `Bearer ${accessToken}`,
          'Content-Type': 'application/json'
        }
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

export const FetchCommissionById = async (userId) => {
  try {
    const response = await axios.post(
      `/api/auth/Settings/Commission/fetchById/?pk=${pk}&userId=${
        userId ?? appConfig.USER_ID
      }`, {}, 
      {
        headers: {
          'Authorization': `Bearer ${accessToken}`,
          'Content-Type': 'application/json'
        }
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};
