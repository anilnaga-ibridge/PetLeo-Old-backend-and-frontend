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

export const addNewTrainer = async (data, userId) => {
  try {
    const response = await axios.post(
      `/api/auth/Service/Trainer/add/`,
      data,
      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "application/json",
        },
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

export const updateTrainer = async (data, userId) => {
  try {
    const response = await axios.post(
      `/api/auth/Service/Trainer/update/`,
      {},
     {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "application/json",
        },
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

export const deleteTrainer = async (data, userId) => {
  try {
    const response = await axios.post(
      `/api/auth/Service/Trainer/delete/`,
      {},
     {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "application/json",
        },
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

export const fetchAllTrainers = async (userId) => {
  try {
    const response = await axios.post(
      `/api/auth/Service/Trainer/fetchAll/`,
      {},
     {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "application/json",
        },
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

export const fetchAllTrainingServices = async (userId) => {
  try {
    const response = await axios.post(
      `/api/auth/Service/Training/serviceFacility/fetchAll/`,
      {},
     {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "application/json",
        },
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

export const addNewTrainingBooking = async (data, userId) => {
  try {
    const response = await axios.post(
      `/api/auth/Service/Training/Booking/add/`,
      data,
     {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "application/json",
        },
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

export const updateTrainingBooking = async (data, userId) => {
  try {
    const response = await axios.post(
      `/api/auth/Service/Training/Booking/update/?pk=${data}`,
      {},
     {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "application/json",
        },
      }
    );
    return response;
  } catch (error) {
    return response;
  }
};

export const deleteTrainingBooking = async (data, userId) => {
  try {
    const response = await axios.post(
      `/api/auth/Service/Training/Booking/delete/?pk=${data}`,
      {},
     {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "application/json",
        },
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

export const fetchAllTrainingBookings = async (data, userId) => {
  try {
    const requestData = { ...data };

    // If the user role is 'subuser', add 'subuserId' to the request data
    if (appConfig.user_role === "subuser") {
      requestData.userId = appConfig.SUBUSER_ID;
      requestData.role_id = appConfig.role_id;
    } else {
      requestData.userId = appConfig.USER_ID;
    }
    const response = await axios.post(
      `/api/auth/Service/Training/Booking/fetchAll/`,
      requestData,
      {},
     {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "application/json",
        },
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};
