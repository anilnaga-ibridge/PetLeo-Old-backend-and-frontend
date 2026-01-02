import appConfig from "@/services/appConfig";
import axios from "axios";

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

export const fetchAllBoarders = async (userId) => {
  try {
    const response = await axios.post(
      `/api/auth/Service/BoarderList/fetchAll/?userId=${
        userId ?? appConfig.USER_ID
      }`,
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

export const fetchAllServiceFacility = async (userId) => {
  try {
    const response = await axios.post(
      `/api/auth/Service/BoardingServiceFacility/fetchAll/`,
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

export const createBoardingBooking = async (data, userId) => {
  try {
    const response = await axios.post(
      `/api/auth/Service/Boarding/Booking/add/`,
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

export const fetchAllBoardingBookings = async (userId, data) => {
  try {
    const response = await axios.post(
      `/api/auth/Service/Boarding/Booking/fetchAll/`,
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

export const deleteBoardingBooking = async (data, userId) => {
  try {
    const response = await axios.post(
      `/api/auth/Service/Boarding/Booking/delete/?bookingId=${data}&userId=${
        userId ?? appConfig.USER_ID
      }`,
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
